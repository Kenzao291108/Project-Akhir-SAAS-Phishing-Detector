// Core data types for Phishing Detector
// Disesuaikan dengan response format Flask API (hybrid detector)

// ── Request ──────────────────────────────────────────────────

export interface URLCheckRequest {
  url: string;
}

// ── Response dari Flask API ───────────────────────────────────

export interface ContentSignals {
  fetch_success:    boolean;
  has_login_form:   boolean;
  form_external:    boolean;
  has_favicon:      boolean;
  title_mismatch:   boolean;
  has_copyright:    boolean;
  suspicious_js:    number;
  redirects:        number;
  word_count:       number;
  has_social_links: boolean;
}

export interface ScoreBreakdown {
  url_score:     number;
  content_score: number | null;
  final_score:   number;
}

export interface URLCheckResponse {
  status:           string;              // "ok" | "error"
  url:              string;
  label:            "phishing" | "legitimate";
  probability:      number;             // 0.0 – 1.0
  confidence:       string;             // "94.3%"
  risk_level:       "LOW" | "MEDIUM" | "HIGH";
  decision_source:  string;             // "url_only" | "hybrid" | "url_only_fetch_failed"
  latency_ms:       number;
  scores:           ScoreBreakdown;
  layer1_ms:        number;
  layer2_ms:        number;
  content_signals?: ContentSignals;     // hanya ada jika layer 2 jalan
}

// ── State internal app ────────────────────────────────────────

export type DetectionStatus = "AMAN" | "MENCURIGAKAN" | "PHISHING";

export interface DetectionResult {
  status:      DetectionStatus;
  confidence:  number;             // nilai numerik 0-100
  explanation: string;
  // Data tambahan dari API untuk tampilan detail
  risk_level?:      "LOW" | "MEDIUM" | "HIGH";
  decision_source?: string;
  scores?:          ScoreBreakdown;
  content_signals?: ContentSignals;
}

export interface ValidationResult {
  valid: boolean;
  error?: "empty" | "invalid_format";
}

export type AppState =
  | { status: "idle" }
  | { status: "loading"; url: string }
  | { status: "success"; url: string; result: DetectionResult }
  | { status: "error"; message: string };

export interface URLCheckHistoryItem {
  url:       string;
  result:    DetectionResult;
  checkedAt: string;
}