import pickle
import logging
import time
import numpy as np
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
import torch

from model import PhishingPredictor
from url_feature_extractor import URLFeatureExtractor
from content_extractor import ContentExtractor

log = logging.getLogger(__name__)

URL_HIGH_CONF = 0.80
URL_LOW_CONF  = 0.20

URL_WEIGHT     = 0.45
CONTENT_WEIGHT = 0.55

PHISHING_THRESHOLD = 0.50

CONTENT_WEIGHTS = {
    "has_login_form":        +0.15,
    "form_action_external":  +0.35,
    "has_favicon":           -0.10,
    "title_brand_mismatch":  +0.25,
    "has_copyright":         -0.10,
    "external_script_ratio": +0.10,
    "redirect_count":        +0.05,
    "has_popup":             +0.10,
    "iframe_count":          +0.05,
    "dom_word_count":        -0.05,
    "has_social_links":      -0.10,
    "input_field_count":     +0.05,
    "hidden_field_count":    +0.10,
    "suspicious_js_count":   +0.15,
}

def compute_content_score(features: dict) -> float:
    if not features.get("page_fetch_success", 0):
        return 0.5

    score = 0.5
    norm = {
        "has_login_form":        features.get("has_login_form", 0),
        "form_action_external":  features.get("form_action_external", 0),
        "has_favicon":           features.get("has_favicon", 0),
        "title_brand_mismatch":  features.get("title_brand_mismatch", 0),
        "has_copyright":         features.get("has_copyright", 0),
        "external_script_ratio": min(features.get("external_script_ratio", 0), 1.0),
        "redirect_count":        min(features.get("redirect_count", 0) / 5.0, 1.0),
        "has_popup":             features.get("has_popup", 0),
        "iframe_count":          min(features.get("iframe_count", 0) / 5.0, 1.0),
        "dom_word_count":        min(features.get("dom_word_count", 0) / 500.0, 1.0),
        "has_social_links":      features.get("has_social_links", 0),
        "input_field_count":     min(features.get("input_field_count", 0) / 10.0, 1.0),
        "hidden_field_count":    min(features.get("hidden_field_count", 0) / 5.0, 1.0),
        "suspicious_js_count":   min(features.get("suspicious_js_count", 0) / 5.0, 1.0),
    }

    for k, w in CONTENT_WEIGHTS.items():
        score += w * norm.get(k, 0)

    return float(np.clip(score, 0.0, 1.0))


class HybridDetector:
    def __init__(self, checkpoint="model/best_model.pt", scaler="model/scaler.pkl", device="cpu", content_timeout=8):
        with open(scaler, "rb") as f:
            scaler_obj = pickle.load(f)

        self.url_predictor = PhishingPredictor(checkpoint, scaler_obj, device)
        self.content_extractor = ContentExtractor(timeout=content_timeout)
        self._executor = ThreadPoolExecutor(max_workers=4)

    def predict(self, url: str, force_content: bool = False) -> dict:
        t0 = time.time()
        url = str(url).strip()

        url_score = self.url_predictor.predict([url])[0]["prob"]
        needs_content = force_content or (URL_LOW_CONF <= url_score <= URL_HIGH_CONF)

        content_features = None
        content_score = None
        final_score = url_score
        source = "url_only"
        t2 = 0.0

        if needs_content:
            t1 = time.time()
            try:
                future = self._executor.submit(self.content_extractor.extract, url)
                content_features = future.result(timeout=self.content_extractor.timeout + 2)
                content_score = compute_content_score(content_features)
                t2 = time.time() - t1

                if content_features.get("page_fetch_success", 0):
                    final_score = (URL_WEIGHT * url_score) + (CONTENT_WEIGHT * content_score)
                    source = "hybrid"
                else:
                    source = "url_only_fetch_failed"

            except (FutureTimeoutError, Exception):
                source = "url_only_fetch_timeout"

        prob = final_score
        result = {
            "url": url,
            "label": "phishing" if prob >= PHISHING_THRESHOLD else "legitimate",
            "probability": round(float(prob), 6),
            "confidence": f"{max(prob, 1-prob)*100:.1f}%",
            "risk_level": _risk_level(prob),
            "decision_source": source,
            "latency_ms": int((time.time() - t0) * 1000),
            "scores": {
                "url_score": round(float(url_score), 4),
                "content_score": round(float(content_score), 4) if content_score is not None else None,
                "final_score": round(float(prob), 4),
            },
        }

        if content_features:
            result["content_signals"] = {
                "fetch_success": bool(content_features.get("page_fetch_success")),
                "has_login_form": bool(content_features.get("has_login_form")),
                "form_external": bool(content_features.get("form_action_external")),
                "has_favicon": bool(content_features.get("has_favicon")),
                "title_mismatch": bool(content_features.get("title_brand_mismatch")),
                "suspicious_js": int(content_features.get("suspicious_js_count", 0)),
            }

        return result

    def predict_batch(self, urls: list[str], force_content=False, max_workers=3) -> list[dict]:
        from concurrent.futures import as_completed

        url_scores = {u: self.url_predictor.predict([u])[0]["prob"] for u in urls}
        needs = {u for u, s in url_scores.items() if force_content or (URL_LOW_CONF <= s <= URL_HIGH_CONF)}

        content_map = {}
        if needs:
            with ThreadPoolExecutor(max_workers=max_workers) as ex:
                futures = {ex.submit(self.content_extractor.extract, u): u for u in needs}
                for f in as_completed(futures, timeout=30):
                    u = futures[f]
                    try:
                        content_map[u] = f.result()
                    except:
                        content_map[u] = None

        results = []
        for u in urls:
            us = url_scores[u]
            cf = content_map.get(u)

            if cf and cf.get("page_fetch_success"):
                cs = compute_content_score(cf)
                fs = (URL_WEIGHT * us) + (CONTENT_WEIGHT * cs)
                src = "hybrid"
            else:
                cs = None
                fs = us
                src = "url_only" if u not in needs else "url_only_fetch_failed"

            results.append({
                "url": u,
                "label": "phishing" if fs >= PHISHING_THRESHOLD else "legitimate",
                "probability": round(float(fs), 6),
                "confidence": f"{max(fs, 1-fs)*100:.1f}%",
                "risk_level": _risk_level(fs),
                "decision_source": src,
                "scores": {
                    "url_score": round(float(us), 4),
                    "content_score": round(float(cs), 4) if cs is not None else None,
                    "final_score": round(float(fs), 4),
                },
            })

        return results

    def close(self):
        self._executor.shutdown(wait=False)


def _risk_level(p: float) -> str:
    if p >= 0.85: return "HIGH"
    if p >= 0.50: return "MEDIUM"
    return "LOW"