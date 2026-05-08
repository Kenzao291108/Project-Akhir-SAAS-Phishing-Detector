"""
Flask API — Hybrid Phishing Detection (URL + Content)
======================================================
REST API dengan sistem 2-layer:
    Layer 1: analisis URL (selalu, ~15ms)
    Layer 2: fetch & analisis konten HTML (jika layer 1 tidak yakin, ~2-5s)

Endpoint:
    GET  /                    → info API & status
    GET  /health              → health check
    POST /predict             → prediksi satu URL (hybrid)
    POST /predict/batch       → prediksi banyak URL (maks 50)
    POST /predict/url-only    → prediksi URL saja tanpa fetch (cepat)

Cara jalankan:
    python app.py
    python app.py --checkpoint checkpoints/best_model.pt --scaler checkpoints/scaler.pkl
"""

import time
import logging
import argparse
import urllib3
from pathlib import Path
from datetime import datetime
from functools import wraps

from flask import Flask, request, jsonify

# Flask-CORS: izinkan request dari browser (React dev server)
try:
    from flask_cors import CORS
    _cors_available = True
except ImportError:
    _cors_available = False

urllib3.disable_warnings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

app        = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# Aktifkan CORS agar browser React bisa akses API
if _cors_available:
    CORS(app, resources={r"/*": {"origins": "*"}})
else:
    # Fallback manual jika flask-cors tidak terinstall
    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"]  = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
        return response

    @app.route("/<path:path>", methods=["OPTIONS"])
    @app.route("/", methods=["OPTIONS"])
    def handle_options(path=""):
        return "", 204

detector   = None
model_info = {}
start_time = time.time()


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def error_response(message: str, code: int = 400):
    return jsonify({"status": "error", "message": message, "code": code}), code


def require_model(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if detector is None:
            return error_response("Model belum dimuat.", 503)
        return f(*args, **kwargs)
    return wrapper


def validate_url(url: str) -> tuple[bool, str]:
    if not url or not isinstance(url, str):
        return False, "URL harus berupa string"
    url = url.strip()
    if len(url) < 10:
        return False, "URL terlalu pendek"
    if len(url) > 2048:
        return False, "URL terlalu panjang (maks 2048 karakter)"
    if not url.startswith(("http://", "https://")):
        return False, "URL harus diawali http:// atau https://"
    return True, ""


# ─────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    uptime = int(time.time() - start_time)
    return jsonify({
        "name":       "Phishing Detection API — Hybrid Mode",
        "version":    "2.0.0",
        "status":     "ready" if detector else "not_ready",
        "uptime_sec": uptime,
        "model_info": model_info,
        "detection_mode": {
            "layer1": "URL analysis (29 fitur + CNN+BiLSTM, ~15ms)",
            "layer2": "Content analysis (fetch HTML + 15 fitur, ~2-5s)",
            "logic":  "Layer 2 hanya jalan jika skor layer 1 antara 0.20-0.80",
        },
        "endpoints": {
            "POST /predict":          "Prediksi hybrid (URL + content jika perlu)",
            "POST /predict/batch":    "Prediksi batch hybrid (maks 20 URL)",
            "POST /predict/url-only": "Prediksi URL saja, tanpa fetch (cepat)",
            "GET  /health":           "Health check",
        },
    })


@app.route("/health", methods=["GET"])
def health():
    if detector is None:
        return jsonify({"status": "unhealthy"}), 503
    return jsonify({
        "status":  "healthy",
        "uptime":  int(time.time() - start_time),
        "time":    datetime.now().isoformat(),
    })


@app.route("/predict", methods=["POST"])
@require_model
def predict_hybrid():
    """
    Prediksi satu URL dengan mode hybrid.

    Request:
        {"url": "https://unity.com"}
        {"url": "...", "force_content": true}  ← paksa fetch meski sudah yakin

    Response:
        {
            "status": "ok",
            "url": "...",
            "label": "legitimate" | "phishing",
            "probability": 0.123,
            "confidence": "87.7%",
            "risk_level": "LOW" | "MEDIUM" | "HIGH",
            "decision_source": "url_only" | "hybrid" | "url_only_fetch_failed",
            "scores": {
                "url_score": 0.15,
                "content_score": 0.12,
                "final_score": 0.13
            },
            "content_signals": { ... },  ← hanya ada jika layer 2 jalan
            "latency_ms": 2150
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body harus JSON dengan key 'url'")

    url = data.get("url", "").strip()
    valid, msg = validate_url(url)
    if not valid:
        return error_response(msg)

    force_content = bool(data.get("force_content", False))

    try:
        result = detector.predict(url, force_content=force_content)
        result["status"] = "ok"

        log.info(
            f"[{result['label'].upper():10s}] "
            f"{result['risk_level']:6s} | "
            f"src={result['decision_source']:25s} | "
            f"{result['latency_ms']}ms | "
            f"{url[:70]}"
        )
        return jsonify(result)

    except Exception as e:
        log.exception(f"Predict error: {url}")
        return error_response(f"Prediksi gagal: {str(e)}", 500)


@app.route("/predict/url-only", methods=["POST"])
@require_model
def predict_url_only():
    """
    Prediksi cepat — hanya analisis URL tanpa fetch konten.
    Cocok untuk real-time check atau preview link.
    Latency: ~15ms
    """
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body harus JSON dengan key 'url'")

    url = data.get("url", "").strip()
    valid, msg = validate_url(url)
    if not valid:
        return error_response(msg)

    try:
        result         = detector.predict(url, force_content=False)
        # Override agar tidak fetch konten sama sekali
        result         = detector.url_predictor.predict([url])[0]
        prob           = result["prob"]
        is_phishing    = prob >= 0.50
        confidence     = max(prob, 1 - prob)

        return jsonify({
            "status":          "ok",
            "url":             url,
            "label":           "phishing" if is_phishing else "legitimate",
            "probability":     round(float(prob), 6),
            "confidence":      f"{confidence*100:.1f}%",
            "risk_level":      "HIGH" if prob >= 0.85 else "MEDIUM" if prob >= 0.50 else "LOW",
            "decision_source": "url_only",
            "note":            "Analisis URL saja tanpa fetch konten. Gunakan /predict untuk analisis lengkap.",
        })
    except Exception as e:
        return error_response(str(e), 500)


@app.route("/predict/batch", methods=["POST"])
@require_model
def predict_batch():
    """
    Prediksi batch URL dengan mode hybrid.
    Maks 20 URL per request (karena ada latency fetch).

    Request:
        {
            "urls": ["https://url1.com", "https://url2.com"],
            "force_content": false
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body harus JSON dengan key 'urls'")

    urls = data.get("urls", [])
    if not isinstance(urls, list) or len(urls) == 0:
        return error_response("'urls' harus list tidak kosong")
    if len(urls) > 20:
        return error_response("Maksimal 20 URL per batch request (karena ada fetch konten)")

    force_content = bool(data.get("force_content", False))

    # Validasi semua URL
    errors, valid_urls = [], []
    for i, url in enumerate(urls):
        url = str(url).strip()
        ok, msg = validate_url(url)
        if not ok:
            errors.append({"index": i, "url": url, "error": msg})
        else:
            valid_urls.append((i, url))

    if not valid_urls:
        return error_response(f"Semua URL tidak valid: {errors}")

    t0 = time.time()
    try:
        url_list = [u for _, u in valid_urls]
        raw_results = detector.predict_batch(url_list, force_content=force_content)
    except Exception as e:
        log.exception("Batch predict error")
        return error_response(str(e), 500)

    latency_ms = int((time.time() - t0) * 1000)

    # Susun hasil dengan index asli
    results = []
    n_phishing = 0
    n_hybrid   = 0
    for (orig_idx, url), r in zip(valid_urls, raw_results):
        r["index"] = orig_idx
        if r["label"] == "phishing":
            n_phishing += 1
        if r.get("decision_source") == "hybrid":
            n_hybrid += 1
        results.append(r)

    for e in errors:
        results.append({"index": e["index"], "url": e["url"], "label": "error", "error": e["error"]})

    results.sort(key=lambda x: x["index"])

    return jsonify({
        "status":     "ok",
        "count":      len(urls),
        "results":    results,
        "summary": {
            "total":      len(urls),
            "processed":  len(valid_urls),
            "phishing":   n_phishing,
            "legitimate": len(valid_urls) - n_phishing,
            "hybrid_analyzed": n_hybrid,
            "url_only":   len(valid_urls) - n_hybrid,
            "errors":     len(errors),
        },
        "latency_ms": latency_ms,
    })


# ─────────────────────────────────────────────
# Error handlers
# ─────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return error_response("Endpoint tidak ditemukan", 404)

@app.errorhandler(405)
def method_not_allowed(e):
    return error_response("Method tidak diizinkan", 405)


# ─────────────────────────────────────────────
# Startup
# ─────────────────────────────────────────────

def load_detector(checkpoint: str, scaler: str, device: str = "cpu"):
    global detector, model_info

    if not Path(checkpoint).exists():
        raise FileNotFoundError(f"Checkpoint tidak ditemukan: {checkpoint}")
    if not Path(scaler).exists():
        raise FileNotFoundError(f"Scaler tidak ditemukan: {scaler}")

    from hybrid_detector import HybridDetector
    import torch

    detector = HybridDetector(
        checkpoint=checkpoint,
        scaler=scaler,
        device=device,
    )

    ckpt = torch.load(checkpoint, map_location=device)
    model_info = {
        "checkpoint":    checkpoint,
        "trained_epoch": ckpt.get("epoch", "?"),
        "val_f1":        round(ckpt.get("val_f1", 0), 4),
        "val_auc":       round(ckpt.get("val_auc", 0), 4),
        "device":        device,
        "loaded_at":     datetime.now().isoformat(),
    }

    log.info(f"Model siap — val_f1={model_info['val_f1']} | device={device}")


def main():
    parser = argparse.ArgumentParser(description="Hybrid Phishing Detection API")
    parser.add_argument("--checkpoint", type=str, default="model/best_model.pt")
    parser.add_argument("--scaler",     type=str, default="model/scaler.pkl")
    parser.add_argument("--host",       type=str, default="127.0.0.1")
    parser.add_argument("--port",       type=int, default=5000)
    parser.add_argument("--debug",      action="store_true")
    parser.add_argument("--device",     type=str, default="cpu")
    args = parser.parse_args()

    try:
        load_detector(args.checkpoint, args.scaler, args.device)
    except FileNotFoundError as e:
        log.error(str(e))
        log.error("Jalankan training dulu: python model.py --features data/*.csv")
        return

    log.info(f"Server: http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()