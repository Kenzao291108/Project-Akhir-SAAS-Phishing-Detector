import re
import logging
from urllib.parse import urlparse

log = logging.getLogger(__name__)

FETCH_TIMEOUT = 8
MAX_CONTENT_LEN = 500_000

SOCIAL_DOMAINS = {
    "facebook.com","twitter.com","instagram.com","linkedin.com",
    "youtube.com","tiktok.com","pinterest.com","reddit.com",
    "github.com","t.me","wa.me",
}

SUSPICIOUS_JS_PATTERNS = [
    r"eval\s*\(",
    r"document\.write\s*\(",
    r"window\.location\s*=",
    r"window\.location\.replace\s*\(",
    r"unescape\s*\(",
    r"atob\s*\(",
    r"String\.fromCharCode\s*\(",
    r"setTimeout\s*\(\s*['\"]",
    r"onmouseout\s*=",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "text/html,*/*",
    "Accept-Language": "en-US,en;q=0.9",
}

DEFAULT_FEATURES = {
    "has_login_form":0,
    "form_action_external":0,
    "has_favicon":0,
    "title_brand_mismatch":0,
    "has_copyright":0,
    "external_script_ratio":0.0,
    "redirect_count":0,
    "has_popup":0,
    "iframe_count":0,
    "dom_word_count":0,
    "has_social_links":0,
    "input_field_count":0,
    "hidden_field_count":0,
    "suspicious_js_count":0,
    "page_fetch_success":0,
}

CONTENT_FEATURE_COLS = list(DEFAULT_FEATURES.keys())


class ContentExtractor:

    def __init__(self, timeout: int = FETCH_TIMEOUT):
        self.timeout = timeout
        self._session = None

    def _get_session(self):
        if self._session is None:
            import requests
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry

            session = requests.Session()
            retry = Retry(total=1, backoff_factor=0.3, status_forcelist=[500,502,503,504])
            adapter = HTTPAdapter(max_retries=retry)
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            session.headers.update(HEADERS)
            self._session = session
        return self._session

    def extract(self, url: str) -> dict:
        try:
            html, final_url, redirect_count = self._fetch(url)
            if html is None:
                return dict(DEFAULT_FEATURES)

            features = self._analyze(html, final_url, redirect_count)
            features["page_fetch_success"] = 1
            return features
        except Exception:
            return dict(DEFAULT_FEATURES)

    def _fetch(self, url: str):
        import requests

        session = self._get_session()
        try:
            resp = session.get(
                url,
                timeout=self.timeout,
                allow_redirects=True,
                stream=True,
                verify=False,
            )

            redirect_count = len(resp.history)
            final_url = resp.url

            content_type = resp.headers.get("content-type", "")
            if "text/html" not in content_type and "text/" not in content_type:
                return None, url, 0

            content = b""
            for chunk in resp.iter_content(chunk_size=8192):
                content += chunk
                if len(content) > MAX_CONTENT_LEN:
                    break

            html = content.decode("utf-8", errors="replace")
            return html, final_url, redirect_count

        except Exception:
            return None, url, 0

    def _analyze(self, html: str, final_url: str, redirect_count: int) -> dict:
        domain = urlparse(final_url).netloc.lower()
        html_lower = html.lower()

        has_password = bool(re.search(r'<input[^>]+type\s*=\s*["\']password["\']', html, re.IGNORECASE))

        form_external = 0
        form_actions = re.findall(r'<form[^>]+action\s*=\s*["\']([^"\']+)["\']', html, re.IGNORECASE)
        for action in form_actions:
            if action.startswith(("http://","https://")):
                action_domain = urlparse(action).netloc.lower()
                if action_domain and action_domain != domain:
                    form_external = 1
                    break

        has_favicon = bool(re.search(r'<link[^>]+rel\s*=\s*["\'][^"\']*icon[^"\']*["\']', html, re.IGNORECASE))

        title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
        title_text = title_match.group(1).lower().strip() if title_match else ""
        domain_parts = domain.replace("www.","").split(".")
        domain_name = domain_parts[0] if domain_parts else ""

        title_mismatch = int(
            bool(title_text) and
            len(domain_name) > 3 and
            domain_name not in title_text and
            domain_name not in html_lower[:2000]
        )

        has_copyright = int(bool(re.search(r'(©|\&copy;|copyright\s+\d{4})', html, re.IGNORECASE)))

        all_scripts = re.findall(r'<script[^>]+src\s*=\s*["\']([^"\']+)["\']', html, re.IGNORECASE)
        external_scripts = sum(
            1 for s in all_scripts
            if s.startswith(("http://","https://")) and
               urlparse(s).netloc.lower() != domain
        )
        ext_script_ratio = round(external_scripts / max(len(all_scripts),1), 4)

        has_popup = int(bool(re.search(r'(window\.alert\s*\(|confirm\s*\(|prompt\s*\(|\.popup\s*\()', html, re.IGNORECASE)))

        iframe_count = len(re.findall(r'<iframe', html, re.IGNORECASE))

        text_only = re.sub(r'<[^>]+>', ' ', html)
        text_only = re.sub(r'\s+', ' ', text_only).strip()
        word_count = len(text_only.split())

        has_social = 0
        all_links = re.findall(r'href\s*=\s*["\']([^"\']+)["\']', html, re.IGNORECASE)
        for link in all_links:
            link_domain = urlparse(link).netloc.lower().replace("www.","")
            if any(sd in link_domain for sd in SOCIAL_DOMAINS):
                has_social = 1
                break

        input_count = len(re.findall(r'<input', html, re.IGNORECASE))

        hidden_count = len(re.findall(
            r'<input[^>]+type\s*=\s*["\']hidden["\']',
            html, re.IGNORECASE
        ))

        susp_js = sum(
            1 for pat in SUSPICIOUS_JS_PATTERNS
            if re.search(pat, html, re.IGNORECASE)
        )

        return {
            "has_login_form": int(has_password),
            "form_action_external": form_external,
            "has_favicon": int(has_favicon),
            "title_brand_mismatch": title_mismatch,
            "has_copyright": has_copyright,
            "external_script_ratio": ext_script_ratio,
            "redirect_count": redirect_count,
            "has_popup": has_popup,
            "iframe_count": iframe_count,
            "dom_word_count": min(word_count, 50000),
            "has_social_links": has_social,
            "input_field_count": input_count,
            "hidden_field_count": hidden_count,
            "suspicious_js_count": susp_js,
        }