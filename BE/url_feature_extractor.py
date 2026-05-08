import re
import math
import pandas as pd
from urllib.parse import urlparse
from collections import Counter

SUSPICIOUS_KEYWORDS = [
    "login", "signin", "verify", "secure", "account", "update",
    "banking", "paypal", "ebay", "amazon", "apple", "microsoft",
    "confirm", "password", "credential", "wallet", "support",
]

SUSPICIOUS_TLDS = {
    ".tk", ".ml", ".ga", ".cf", ".gq",
    ".xyz", ".top", ".club", ".work",
    ".zip", ".mov",
}

LEGIT_TLDS = {".com", ".org", ".net", ".edu", ".gov", ".co.id", ".ac.id"}

IP_PATTERN = re.compile(
    r"((\d{1,3}\.){3}\d{1,3})|(\[?[0-9a-fA-F:]+\]?)"
)

KNOWN_BRANDS = {
    "google", "bing", "yahoo", "duckduckgo", "baidu", "yandex",
    "facebook", "instagram", "twitter", "linkedin", "tiktok",
    "youtube", "reddit", "pinterest", "snapchat", "tumblr",
    "whatsapp", "telegram", "discord", "twitch",
    "amazon", "ebay", "alibaba", "aliexpress", "etsy",
    "walmart", "target", "bestbuy", "shopify",
    "tokopedia", "shopee", "bukalapak", "lazada", "blibli",
    "traveloka", "tiket", "gojek", "grab",
    "microsoft", "apple", "github", "gitlab", "stackoverflow",
    "cloudflare", "dropbox", "notion", "slack", "zoom",
    "figma", "canva", "trello", "asana", "atlassian",
    "paypal", "visa", "mastercard", "stripe", "wise",
    "klikbca", "bca", "bni", "bri", "mandiri",
    "dana", "ovo", "gopay", "linkaja",
    "netflix", "spotify", "steam", "epicgames",
    "openai", "chatgpt", "gemini", "anthropic",
}

OBFUSCATION_CHARS = set("0134@")

def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = Counter(s)
    total = len(s)
    return -sum((c / total) * math.log2(c / total) for c in freq.values())

def _safe_port(parsed):
    try:
        return parsed.port or 0
    except:
        return 0

def _normalize_typo(text: str) -> str:
    text = text.lower()
    text = text.replace("vv", "w").replace("rn", "m")
    for a, b in [("0","o"), ("1","l"), ("3","e"), ("4","a"), ("5","s"), ("@","a")]:
        text = text.replace(a, b)
    return text

def _extract_domain_name(domain: str) -> str:
    parts = domain.replace("www.", "").split(".")
    return parts[-2] if len(parts) >= 2 else (parts[0] if parts else "")

def _get_subdomains(domain: str):
    parts = domain.replace("www.", "").split(".")
    return parts[:-2] if len(parts) > 2 else []

def _is_random_string(s: str) -> bool:
    if not s or len(s) < 3:
        return False

    s = s.lower()
    alpha = [c for c in s if c.isalpha()]
    if len(alpha) < 3:
        return False

    vowels = set("aeiou")
    vowel_ratio = sum(c in vowels for c in alpha) / len(alpha)

    consec = cur = 0
    for c in s:
        if c.isalpha() and c not in vowels:
            cur += 1
            consec = max(consec, cur)
        else:
            cur = 0

    if consec >= 4:
        return True

    ent = shannon_entropy(s)
    return ent > 3.0 and vowel_ratio < 0.2

class URLFeatureExtractor:
    def extract(self, url: str) -> dict:
        url = self._normalize_url(url)
        parsed = self._safe_parse(url)

        out = {}
        out.update(self._length_features(url, parsed))
        out.update(self._char_features(url))
        out.update(self._structure_features(parsed))
        out.update(self._domain_features(parsed))
        out.update(self._lexical_features(url, parsed))
        out.update(self._brand_features(parsed))
        return out

    def extract_batch(self, urls: list):
        return pd.DataFrame([self.extract(u) for u in urls])

    def _normalize_url(self, url: str):
        return str(url).strip()

    def _safe_parse(self, url: str):
        if not re.match(r"^https?://", url, re.I):
            url = "http://" + url
        try:
            return urlparse(url)
        except:
            return urlparse("")

    def _length_features(self, url, parsed):
        return {
            "url_length": len(url),
            "domain_length": len(parsed.netloc or ""),
            "path_length": len(parsed.path or ""),
        }

    def _char_features(self, url):
        return {
            "count_at": url.count("@"),
            "count_hyphen": url.count("-"),
            "count_dot": url.count("."),
            "count_double_slash": max(url.count("//") - 1, 0),
            "count_percent": url.count("%"),
            "count_question": url.count("?"),
            "count_ampersand": url.count("&"),
        }

    def _structure_features(self, parsed):
        domain = parsed.netloc or ""
        path = parsed.path or ""
        clean = re.sub(r"^www\.", "", domain.lower().split(":")[0])

        return {
            "is_https": int(parsed.scheme.lower() == "https"),
            "has_ip_address": int(bool(IP_PATTERN.match(domain))),
            "subdomain_count": clean.count("."),
            "path_depth": len([p for p in path.split("/") if p]),
            "has_port": int(bool(_safe_port(parsed))),
            "query_length": len(parsed.query or ""),
        }

    def _domain_features(self, parsed):
        domain = (parsed.netloc or "").split(":")[0].lower()
        parts = domain.split(".")
        tld = "." + parts[-1] if len(parts) >= 2 else ""

        digit_count = sum(c.isdigit() for c in domain.replace(".", ""))
        alpha_count = sum(c.isalpha() for c in domain)

        return {
            "suspicious_tld": int(tld in SUSPICIOUS_TLDS),
            "legitimate_tld": int(any(domain.endswith(t) for t in LEGIT_TLDS)),
            "digit_count_in_domain": digit_count,
            "digit_letter_ratio": round(digit_count / max(alpha_count, 1), 4),
            "tld_length": len(tld),
        }

    def _lexical_features(self, url, parsed):
        domain = (parsed.netloc or "").lower().split(":")[0]
        main = _extract_domain_name(domain)

        return {
            "suspicious_keyword_count": sum(k in url.lower() for k in SUSPICIOUS_KEYWORDS),
            "domain_entropy": round(shannon_entropy(domain), 4),
            "alpha_ratio": round(sum(c.isalpha() for c in url) / max(len(url), 1), 4),
            "max_token_length": max((len(t) for t in re.split(r"[/\-._?=&@]", url)), default=0),
            "is_random_domain": int(_is_random_string(main)),
        }

    def _brand_features(self, parsed):
        domain = (parsed.netloc or "").split(":")[0].lower()
        clean = re.sub(r"^www\.", "", domain)

        main = _extract_domain_name(clean)
        subs = _get_subdomains(clean)

        known = int(main in KNOWN_BRANDS)

        impersonation = 0
        if not known and main:
            norm = _normalize_typo(main)
            if norm in KNOWN_BRANDS and norm != main:
                impersonation = 1
            elif any(b in main for b in KNOWN_BRANDS if len(b) >= 5):
                impersonation = 1

        sub_brand = 0
        if not known:
            for s in subs:
                if _normalize_typo(s) in KNOWN_BRANDS:
                    sub_brand = 1
                    break

        return {
            "is_known_brand": known,
            "brand_impersonation": impersonation,
            "subdomain_has_brand": sub_brand,
        }