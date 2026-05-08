# """
# Batch Predict — 2500 URL ke Model Phishing Detection
# =====================================================
# Mengirim 2500 URL ke Flask API, mengumpulkan hasil prediksi,
# dan menyimpannya sebagai CSV siap analisis ML.

# Sumber URL (seimbang):
#     - PhiUSIIL dataset  : 800 phishing + 800 legitimate
#     - malicious_phish   : 450 phishing + 450 legitimate
#     - Total             : 2500 URL (1250 phishing + 1250 legitimate)

# Kolom output CSV:
#     Identitas, label ground truth, hasil prediksi model,
#     skor breakdown, fitur konten (jika berhasil fetch),
#     fitur URL (dihitung lokal), metadata waktu

# Cara pakai:
#     # Pastikan Flask API sudah berjalan: python app.py
#     python batch_predict.py

#     # Opsi tambahan
#     python batch_predict.py --api http://127.0.0.1:5000
#     python batch_predict.py --workers 5 --delay 0.1
#     python batch_predict.py --output results/batch_2500.csv
#     python batch_predict.py --resume               # lanjut dari checkpoint
# """

# import re
# import csv
# import time
# import random
# import logging
# import argparse
# import requests
# import pandas as pd
# from pathlib import Path
# from datetime import datetime
# from urllib.parse import urlparse
# from concurrent.futures import ThreadPoolExecutor, as_completed
# from collections import Counter

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(message)s",
#     datefmt="%H:%M:%S",
# )
# log = logging.getLogger(__name__)

# # ─────────────────────────────────────────────
# # Konstanta
# # ─────────────────────────────────────────────

# PHIUSIIL_PATH  = "PhiUSIIL_Phishing_URL_Dataset.csv"
# MALICIOUS_PATH = "malicious_phish.csv"

# N_PHIUSIIL_PHISHING  = 800
# N_PHIUSIIL_LEGIT     = 800
# N_MALICIOUS_PHISHING = 450
# N_MALICIOUS_LEGIT    = 450

# SUSPICIOUS_TLDS = {
#     "tk","ml","ga","cf","gq","xyz","top","club","work",
#     "zip","mov","ru","cn","pw","cc","ws","biz",
# }

# # ─────────────────────────────────────────────
# # CSV header — semua kolom output
# # ─────────────────────────────────────────────

# CSV_HEADERS = [
#     # Identitas
#     "No", "URL", "Sumber_Dataset", "Waktu_Prediksi",

#     # Ground truth
#     "Label_Asli",           # phishing / legitimate
#     "Label_Asli_Biner",     # 1=phishing, 0=legitimate

#     # Hasil prediksi model
#     "Label_Prediksi",       # phishing / legitimate
#     "Label_Prediksi_Biner", # 1=phishing, 0=legitimate
#     "Prediksi_Benar",       # 1=benar, 0=salah
#     "Status_UI",            # PHISHING / MENCURIGAKAN / AMAN
#     "Risk_Level",           # HIGH / MEDIUM / LOW
#     "Risk_Level_Numerik",   # 2 / 1 / 0
#     "Confidence_Persen",
#     "Metode_Analisis",
#     "Metode_Kode",          # 0=url_only, 1=hybrid, 2=fetch_gagal

#     # Skor model (0-100)
#     "Skor_URL",
#     "Skor_Konten",
#     "Skor_Final",

#     # Fitur konten halaman (layer 2, bisa '-' jika tidak di-fetch)
#     "Fetch_Berhasil",
#     "Ada_Login_Form",
#     "Form_Submit_Eksternal",
#     "Ada_Favicon",
#     "Judul_Tidak_Cocok",
#     "Ada_Copyright",
#     "Ada_Link_Sosial",
#     "Jumlah_JS_Mencurigakan",
#     "Jumlah_Redirect",
#     "Jumlah_Kata_Halaman",
#     "Jumlah_Iframe",
#     "Jumlah_Input_Field",
#     "Jumlah_Hidden_Field",

#     # Fitur URL (dihitung lokal, selalu tersedia)
#     "Panjang_URL",
#     "Panjang_Domain",
#     "Panjang_Path",
#     "Panjang_Query",
#     "Jumlah_Titik",
#     "Jumlah_Hyphen",
#     "Jumlah_Slash",
#     "Jumlah_Underscore",
#     "Jumlah_At",
#     "Jumlah_Persen",
#     "Jumlah_Tanda_Tanya",
#     "Jumlah_Ampersand",
#     "Jumlah_Sama_Dengan",
#     "Ada_IP_Address",
#     "Pakai_HTTPS",
#     "Kedalaman_Path",
#     "Jumlah_Subdomain",
#     "TLD",
#     "Panjang_TLD",
#     "TLD_Mencurigakan",
#     "Ada_Angka_Di_Domain",
#     "Rasio_Digit_URL",
#     "Rasio_Huruf_URL",
#     "Panjang_Token_Terpanjang",
#     "Entropy_Domain",
#     "Ada_Port_Eksplisit",
#     "Ada_Kata_Phishing",    # login, signin, verify, secure, account, dll
#     "Jumlah_Kata_Mencurigakan",
# ]

# # ─────────────────────────────────────────────
# # Fitur URL lokal
# # ─────────────────────────────────────────────

# PHISHING_KEYWORDS = [
#     "login", "signin", "verify", "secure", "account", "update",
#     "banking", "paypal", "ebay", "amazon", "apple", "microsoft",
#     "confirm", "password", "credential", "wallet", "support",
#     "webscr", "cmd", "dispatch", "session",
# ]

# def _entropy(s: str) -> float:
#     if not s: return 0.0
#     from math import log2
#     counts = Counter(s)
#     total  = len(s)
#     return -sum((c/total)*log2(c/total) for c in counts.values())

# def extract_url_features(raw_url: str) -> dict:
#     """Ekstrak fitur URL secara lokal tanpa fetch."""
#     try:
#         url = urlparse(raw_url if raw_url.startswith("http") else "http://" + raw_url)
#     except Exception:
#         return {k: 0 for k in [
#             "panjang_url","panjang_domain","panjang_path","panjang_query",
#             "jumlah_titik","jumlah_hyphen","jumlah_slash","jumlah_underscore",
#             "jumlah_at","jumlah_persen","jumlah_tanda_tanya","jumlah_ampersand",
#             "jumlah_sama_dengan","ada_ip","pakai_https","kedalaman_path",
#             "jumlah_subdomain","tld","panjang_tld","tld_mencurigakan",
#             "ada_angka_domain","rasio_digit","rasio_huruf","panjang_token_max",
#             "entropy_domain","ada_port","ada_kata_phishing","jumlah_kata_mencurigakan",
#         ]}

#     domain      = url.netloc.lower().split(":")[0]
#     clean_dom   = re.sub(r"^www\.", "", domain)
#     parts       = clean_dom.split(".")
#     tld         = parts[-1] if len(parts) >= 2 else ""
#     subdomain_n = max(len(parts) - 2, 0)

#     is_ip  = bool(re.match(r"(\d{1,3}\.){3}\d{1,3}$", domain))
#     path   = url.path or ""
#     query  = url.query or ""
#     depth  = len([p for p in path.split("/") if p])

#     full = raw_url.lower()
#     kw_hits  = sum(1 for kw in PHISHING_KEYWORDS if kw in full)
#     tokens   = re.split(r"[/\-._?=&@%]", raw_url)
#     max_tok  = max((len(t) for t in tokens), default=0)
#     n        = max(len(raw_url), 1)

#     try:
#         port_explicit = int(bool(url.port))
#     except Exception:
#         port_explicit = 0

#     return {
#         "panjang_url":          len(raw_url),
#         "panjang_domain":       len(domain),
#         "panjang_path":         len(path),
#         "panjang_query":        len(query),
#         "jumlah_titik":         raw_url.count("."),
#         "jumlah_hyphen":        raw_url.count("-"),
#         "jumlah_slash":         raw_url.count("/"),
#         "jumlah_underscore":    raw_url.count("_"),
#         "jumlah_at":            raw_url.count("@"),
#         "jumlah_persen":        raw_url.count("%"),
#         "jumlah_tanda_tanya":   raw_url.count("?"),
#         "jumlah_ampersand":     raw_url.count("&"),
#         "jumlah_sama_dengan":   raw_url.count("="),
#         "ada_ip":               int(is_ip),
#         "pakai_https":          int(url.scheme == "https"),
#         "kedalaman_path":       depth,
#         "jumlah_subdomain":     subdomain_n,
#         "tld":                  tld,
#         "panjang_tld":          len(tld),
#         "tld_mencurigakan":     int(tld in SUSPICIOUS_TLDS),
#         "ada_angka_domain":     int(bool(re.search(r"\d", clean_dom.replace(".", "")))),
#         "rasio_digit":          round(sum(c.isdigit() for c in raw_url) / n, 4),
#         "rasio_huruf":          round(sum(c.isalpha() for c in raw_url) / n, 4),
#         "panjang_token_max":    max_tok,
#         "entropy_domain":       round(_entropy(domain), 4),
#         "ada_port":             port_explicit,
#         "ada_kata_phishing":    int(kw_hits > 0),
#         "jumlah_kata_mencurigakan": kw_hits,
#     }


# # ─────────────────────────────────────────────
# # Pembuatan URL list 2500
# # ─────────────────────────────────────────────

# def fix_url(u: str) -> str:
#     u = str(u).strip()
#     return u if u.startswith(("http://", "https://")) else "http://" + u

# def build_url_list(seed: int = 42) -> pd.DataFrame:
#     """
#     Sampel 2500 URL dari kedua dataset.
#     Returns DataFrame dengan kolom [url, label_asli, sumber].
#     """
#     rng = random.Random(seed)
#     rows = []

#     # ── PhiUSIIL ──────────────────────────────
#     if Path(PHIUSIIL_PATH).exists():
#         df = pd.read_csv(PHIUSIIL_PATH)

#         phish = df[df["label"] == 0]["URL"].dropna().tolist()
#         legit = df[df["label"] == 1]["URL"].dropna().tolist()

#         rng.shuffle(phish)
#         rng.shuffle(legit)

#         for url in phish[:N_PHIUSIIL_PHISHING]:
#             rows.append({"url": url, "label_asli": "phishing",   "sumber": "PhiUSIIL"})
#         for url in legit[:N_PHIUSIIL_LEGIT]:
#             rows.append({"url": url, "label_asli": "legitimate", "sumber": "PhiUSIIL"})

#         log.info(f"PhiUSIIL: {N_PHIUSIIL_PHISHING} phishing + {N_PHIUSIIL_LEGIT} legit")
#     else:
#         log.warning(f"File tidak ditemukan: {PHIUSIIL_PATH}")

#     # ── malicious_phish ────────────────────────
#     if Path(MALICIOUS_PATH).exists():
#         df = pd.read_csv(MALICIOUS_PATH)

#         phish = df[df["type"] == "phishing"]["url"].dropna().tolist()
#         legit = df[df["type"] == "benign"]["url"].dropna().tolist()

#         rng.shuffle(phish)
#         rng.shuffle(legit)

#         for url in phish[:N_MALICIOUS_PHISHING]:
#             rows.append({"url": fix_url(url), "label_asli": "phishing",   "sumber": "malicious_phish"})
#         for url in legit[:N_MALICIOUS_LEGIT]:
#             rows.append({"url": fix_url(url), "label_asli": "legitimate", "sumber": "malicious_phish"})

#         log.info(f"malicious_phish: {N_MALICIOUS_PHISHING} phishing + {N_MALICIOUS_LEGIT} legit")
#     else:
#         log.warning(f"File tidak ditemukan: {MALICIOUS_PATH}")

#     df_out = pd.DataFrame(rows)
#     # Shuffle final supaya tidak berurutan per dataset
#     df_out = df_out.sample(frac=1, random_state=seed).reset_index(drop=True)

#     log.info(f"Total URL: {len(df_out)} | phishing={( df_out['label_asli']=='phishing').sum()} | legit={( df_out['label_asli']=='legitimate').sum()}")
#     return df_out


# # ─────────────────────────────────────────────
# # API caller
# # ─────────────────────────────────────────────

# RISK_CODE    = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
# SOURCE_CODE  = {"url_only": 0, "hybrid": 1, "url_only_fetch_failed": 2, "url_only_fetch_timeout": 2}
# SOURCE_LABEL = {
#     "url_only":               "URL saja",
#     "hybrid":                 "URL + Konten",
#     "url_only_fetch_failed":  "URL saja (fetch gagal)",
#     "url_only_fetch_timeout": "URL saja (fetch timeout)",
# }

# def call_api(url: str, api_base: str, session: requests.Session, timeout: int = 30) -> dict | None:
#     """Panggil /predict dan return dict hasil, atau None jika gagal."""
#     try:
#         resp = session.post(
#             f"{api_base}/predict",
#             json={"url": url},
#             timeout=timeout,
#         )
#         if resp.status_code == 200:
#             return resp.json()
#     except Exception as e:
#         log.debug(f"API error [{url[:60]}]: {e}")
#     return None


# def build_row(
#     no: int,
#     url: str,
#     label_asli: str,
#     sumber: str,
#     api_result: dict | None,
#     url_feats: dict,
#     ts: str,
# ) -> list:
#     """Gabungkan semua data menjadi satu baris CSV."""

#     label_asli_biner = 1 if label_asli == "phishing" else 0

#     if api_result and api_result.get("status") == "ok":
#         r  = api_result
#         cs = r.get("content_signals", {}) or {}
#         sc = r.get("scores", {}) or {}

#         label_pred       = r.get("label", "unknown")
#         label_pred_biner = 1 if label_pred == "phishing" else 0
#         prediksi_benar   = int(label_pred_biner == label_asli_biner)
#         risk             = r.get("risk_level", "-")
#         conf_str         = r.get("confidence", "0%")
#         conf_num         = round(float(conf_str.replace("%", "")))

#         # Status UI (sama logika dengan usePhishingDetector.ts)
#         if label_pred == "legitimate":
#             status_ui = "AMAN"
#         elif risk == "MEDIUM":
#             status_ui = "MENCURIGAKAN"
#         else:
#             status_ui = "PHISHING"

#         src     = r.get("decision_source", "url_only")
#         row = [
#             no, url, sumber, ts,
#             label_asli, label_asli_biner,
#             label_pred, label_pred_biner, prediksi_benar,
#             status_ui, risk, RISK_CODE.get(risk, "-"),
#             conf_num,
#             SOURCE_LABEL.get(src, src), SOURCE_CODE.get(src, 2),

#             # Skor
#             round(sc.get("url_score",     0) * 100, 2) if sc else "-",
#             round(sc.get("content_score", 0) * 100, 2) if sc and sc.get("content_score") is not None else "-",
#             round(sc.get("final_score",   0) * 100, 2) if sc else "-",

#             # Konten
#             int(cs.get("fetch_success",    0)),
#             int(cs.get("has_login_form",   0)),
#             int(cs.get("form_external",    0)),
#             int(cs.get("has_favicon",      0)),
#             int(cs.get("title_mismatch",   0)),
#             int(cs.get("has_copyright",    0)),
#             int(cs.get("has_social_links", 0)),
#             cs.get("suspicious_js",  0),
#             cs.get("redirects",      0),
#             cs.get("word_count",     0),
#             cs.get("iframe_count",   0),
#             cs.get("input_field_count",  0),
#             cs.get("hidden_field_count", 0),
#         ]
#     else:
#         # API gagal — isi dengan nilai kosong
#         row = [
#             no, url, sumber, ts,
#             label_asli, label_asli_biner,
#             "ERROR", "-", "-",
#             "-", "-", "-", "-", "-", "-",
#             "-", "-", "-",
#             "-","-","-","-","-","-","-","-","-","-","-","-","-",
#         ]

#     # Fitur URL lokal (selalu ada)
#     row += [
#         url_feats["panjang_url"],
#         url_feats["panjang_domain"],
#         url_feats["panjang_path"],
#         url_feats["panjang_query"],
#         url_feats["jumlah_titik"],
#         url_feats["jumlah_hyphen"],
#         url_feats["jumlah_slash"],
#         url_feats["jumlah_underscore"],
#         url_feats["jumlah_at"],
#         url_feats["jumlah_persen"],
#         url_feats["jumlah_tanda_tanya"],
#         url_feats["jumlah_ampersand"],
#         url_feats["jumlah_sama_dengan"],
#         url_feats["ada_ip"],
#         url_feats["pakai_https"],
#         url_feats["kedalaman_path"],
#         url_feats["jumlah_subdomain"],
#         url_feats["tld"],
#         url_feats["panjang_tld"],
#         url_feats["tld_mencurigakan"],
#         url_feats["ada_angka_domain"],
#         url_feats["rasio_digit"],
#         url_feats["rasio_huruf"],
#         url_feats["panjang_token_max"],
#         url_feats["entropy_domain"],
#         url_feats["ada_port"],
#         url_feats["ada_kata_phishing"],
#         url_feats["jumlah_kata_mencurigakan"],
#     ]

#     return row


# # ─────────────────────────────────────────────
# # Main
# # ─────────────────────────────────────────────

# def main():
#     parser = argparse.ArgumentParser(description="Batch predict 2500 URL ke Flask API")
#     parser.add_argument("--api",      type=str, default="http://127.0.0.1:5000", help="Base URL Flask API")
#     parser.add_argument("--output",   type=str, default=None,   help="Path file output CSV")
#     parser.add_argument("--workers",  type=int, default=4,      help="Jumlah thread paralel (default: 4)")
#     parser.add_argument("--delay",    type=float, default=0.05, help="Jeda antar request dalam detik (default: 0.05)")
#     parser.add_argument("--seed",     type=int, default=42,     help="Random seed untuk sampling URL")
#     parser.add_argument("--resume",   action="store_true",      help="Lanjut dari checkpoint jika ada")
#     parser.add_argument("--timeout",  type=int, default=25,     help="Timeout per request dalam detik")
#     args = parser.parse_args()

#     # Output path
#     ts_file = datetime.now().strftime("%Y%m%d_%H%M")
#     output  = args.output or f"batch_predict_{ts_file}.csv"
#     Path(output).parent.mkdir(parents=True, exist_ok=True)

#     # Cek koneksi API dulu
#     log.info(f"Mengecek koneksi ke {args.api}...")
#     try:
#         r = requests.get(f"{args.api}/health", timeout=5)
#         if r.status_code == 200:
#             log.info("Flask API terhubung.")
#         else:
#             log.warning(f"API merespons dengan status {r.status_code}")
#     except Exception as e:
#         log.error(f"Tidak bisa terhubung ke API: {e}")
#         log.error("Pastikan Flask API sudah berjalan: python app.py")
#         return

#     # Bangun daftar URL
#     df_urls = build_url_list(seed=args.seed)

#     # Resume: skip URL yang sudah ada di output
#     done_urls: set[str] = set()
#     if args.resume and Path(output).exists():
#         try:
#             df_done   = pd.read_csv(output)
#             done_urls = set(df_done["URL"].tolist())
#             log.info(f"Resume: {len(done_urls)} URL sudah selesai, lanjut dari sisa")
#         except Exception:
#             pass

#     # Siapkan session requests
#     session = requests.Session()
#     session.headers.update({"Content-Type": "application/json"})

#     # Buka file CSV untuk ditulis
#     file_exists = Path(output).exists() and args.resume
#     f_out = open(output, "a" if file_exists else "w", newline="", encoding="utf-8-sig")
#     writer = csv.writer(f_out)

#     if not file_exists:
#         writer.writerow(CSV_HEADERS)
#         f_out.flush()

#     # Progress tracking
#     total     = len(df_urls)
#     done      = len(done_urls)
#     errors    = 0
#     t_start   = time.time()

#     log.info(f"Memulai batch predict: {total} URL | workers={args.workers} | delay={args.delay}s")
#     log.info(f"Output: {output}")

#     # Fungsi worker untuk satu URL
#     def process_one(idx_row):
#         idx, row = idx_row
#         url = row["url"]

#         if url in done_urls:
#             return None  # skip

#         url_feats  = extract_url_features(url)
#         ts         = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#         api_result = call_api(url, args.api, session, timeout=args.timeout)

#         if args.delay > 0:
#             time.sleep(args.delay)

#         return build_row(
#             no         = idx + 1,
#             url        = url,
#             label_asli = row["label_asli"],
#             sumber     = row["sumber"],
#             api_result = api_result,
#             url_feats  = url_feats,
#             ts         = ts,
#         )

#     # Proses secara paralel
#     with ThreadPoolExecutor(max_workers=args.workers) as executor:
#         futures = {
#             executor.submit(process_one, (idx, row)): idx
#             for idx, row in df_urls.iterrows()
#         }

#         for future in as_completed(futures):
#             result = future.result()
#             if result is None:
#                 continue  # sudah selesai sebelumnya

#             # Cek apakah API error
#             if result[6] == "ERROR":
#                 errors += 1
#             else:
#                 done += 1

#             writer.writerow(result)
#             f_out.flush()

#             # Progress setiap 50 URL
#             processed = done + errors - len(done_urls)
#             if processed % 50 == 0 or processed == total:
#                 elapsed  = time.time() - t_start
#                 rate     = processed / max(elapsed, 1)
#                 eta_sec  = (total - processed) / max(rate, 0.1)
#                 log.info(
#                     f"Progress: {processed}/{total} ({processed/total*100:.1f}%) | "
#                     f"OK={done} Error={errors} | "
#                     f"Speed={rate:.1f} URL/s | ETA={eta_sec/60:.1f} menit"
#                 )

#     f_out.close()

#     # Ringkasan akhir
#     elapsed = time.time() - t_start
#     df_result = pd.read_csv(output)
#     n_ok = len(df_result[df_result["Label_Prediksi"] != "ERROR"])

#     print("\n" + "="*65)
#     print("BATCH PREDICT SELESAI")
#     print("="*65)
#     print(f"  Total URL      : {total:,}")
#     print(f"  Berhasil       : {n_ok:,}")
#     print(f"  Error/timeout  : {errors:,}")
#     print(f"  Waktu total    : {elapsed/60:.1f} menit")
#     print(f"  Output         : {output}")
#     print()

#     if n_ok > 0:
#         phish_pred = (df_result["Label_Prediksi"] == "phishing").sum()
#         legit_pred = (df_result["Label_Prediksi"] == "legitimate").sum()

#         # Akurasi (hanya untuk yang berhasil)
#         df_ok = df_result[df_result["Label_Prediksi"] != "ERROR"].copy()
#         df_ok["Label_Prediksi_Biner"] = pd.to_numeric(df_ok["Label_Prediksi_Biner"], errors="coerce")
#         df_ok["Label_Asli_Biner"]     = pd.to_numeric(df_ok["Label_Asli_Biner"],     errors="coerce")
#         df_ok = df_ok.dropna(subset=["Label_Prediksi_Biner", "Label_Asli_Biner"])

#         acc = (df_ok["Label_Prediksi_Biner"] == df_ok["Label_Asli_Biner"]).mean() * 100

#         print(f"  Hasil prediksi : phishing={phish_pred} | legitimate={legit_pred}")
#         print(f"  Akurasi vs GT  : {acc:.2f}%")
#         print()
#         print(f"  Kolom CSV      : {len(df_result.columns)}")
#         print(f"  Siap untuk     : klasifikasi, regresi, clustering")
#     print("="*65)


# if __name__ == "__main__":
#     main()