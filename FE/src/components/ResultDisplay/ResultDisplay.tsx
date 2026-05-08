import type { DetectionResult } from '../../types';
import styles from './ResultDisplay.module.css';

interface ResultDisplayProps {
  url:     string;
  result:  DetectionResult;
  onReset: () => void;
}

export function ResultDisplay({ url, result, onReset }: ResultDisplayProps) {
  const cardClass =
    result.status === 'AMAN'
      ? styles.cardSafe
      : result.status === 'MENCURIGAKAN'
        ? styles.cardSuspicious
        : styles.cardDanger;

  const icon      = result.status === 'AMAN' ? '🛡️' : result.status === 'MENCURIGAKAN' ? '⚠️' : '🚨';
  const titleText = result.status === 'AMAN'
    ? 'URL Aman'
    : result.status === 'MENCURIGAKAN'
      ? 'URL Mencurigakan'
      : 'Phishing Terdeteksi';

  // Confidence dari API (numerik), bukan hardcode
  const confidenceLabel =
    result.status === 'AMAN'
      ? `${result.confidence}% Aman`
      : result.status === 'MENCURIGAKAN'
        ? `${result.confidence}% Mencurigakan`
        : `${result.confidence}% Berbahaya`;

  // Label sumber analisis
  const sourceLabel: Record<string, string> = {
    'url_only':              'Analisis URL',
    'hybrid':                'Analisis URL + Konten',
    'url_only_fetch_failed': 'Analisis URL (konten tidak bisa diakses)',
    'url_only_fetch_timeout': 'Analisis URL (konten timeout)',
  };
  const sourceText = result.decision_source
    ? (sourceLabel[result.decision_source] ?? result.decision_source)
    : null;

  const cs = result.content_signals;

  return (
    <div className={styles.container}>
      <div className={`${styles.card} ${cardClass}`}>

        {/* Header */}
        <div className={styles.headerRow}>
          <div className={styles.iconWrapper}>{icon}</div>
          <h2 className={styles.label}>{titleText}</h2>
        </div>

        {/* Confidence + sumber */}
        <p className={styles.confidence}>{confidenceLabel}</p>
        {sourceText && (
          <p className={styles.sourceLabel}>Metode: {sourceText}</p>
        )}

        {/* Penjelasan */}
        <p className={styles.explanation}>{result.explanation}</p>

        {/* Skor detail jika ada */}
        {result.scores && (
          <div className={styles.scoreSection}>
            <p className={styles.scoreTitle}>Skor Analisis</p>
            <div className={styles.scoreRow}>
              <span>Skor URL</span>
              <span>{(result.scores.url_score * 100).toFixed(1)}%</span>
            </div>
            {result.scores.content_score !== null && (
              <div className={styles.scoreRow}>
                <span>Skor Konten</span>
                <span>{(result.scores.content_score * 100).toFixed(1)}%</span>
              </div>
            )}
            <div className={`${styles.scoreRow} ${styles.scoreRowFinal}`}>
              <span>Skor Final</span>
              <span>{(result.scores.final_score * 100).toFixed(1)}%</span>
            </div>
          </div>
        )}

        {/* Sinyal konten jika ada */}
        {cs && cs.fetch_success && (
          <div className={styles.signalSection}>
            <p className={styles.scoreTitle}>Sinyal Konten Halaman</p>
            <div className={styles.signalGrid}>
              <SignalBadge label="Favicon"    value={cs.has_favicon}     good={true} />
              <SignalBadge label="Copyright"  value={cs.has_copyright}   good={true} />
              <SignalBadge label="Sosial"     value={cs.has_social_links} good={true} />
              <SignalBadge label="Form eksternal" value={cs.form_external} good={false} />
              <SignalBadge label="Judul mismatch" value={cs.title_mismatch} good={false} />
              <SignalBadge label="JS mencurigakan" value={cs.suspicious_js > 0} good={false} />
            </div>
            {cs.word_count > 0 && (
              <p className={styles.wordCount}>Kata di halaman: {cs.word_count.toLocaleString('id-ID')}</p>
            )}
            {cs.redirects > 0 && (
              <p className={styles.wordCount}>Jumlah redirect: {cs.redirects}</p>
            )}
          </div>
        )}

        {/* URL yang diperiksa */}
        <div className={styles.urlDisplay}>
          <p className={styles.urlLabel}>URL yang diperiksa:</p>
          <p className={styles.urlText}>{url}</p>
        </div>

        <button className={styles.resetButton} onClick={onReset} aria-label="Cek URL lain">
          Cek URL Lain
        </button>
      </div>
    </div>
  );
}

// ── Sub-komponen badge sinyal ─────────────────────────────────

interface SignalBadgeProps {
  label: string;
  value: boolean;
  good:  boolean;   // true = nilai true itu bagus (favicon ada = bagus)
}

function SignalBadge({ label, value, good }: SignalBadgeProps) {
  const isPositive = good ? value : !value;
  return (
    <div className={`${styles.signalBadge} ${isPositive ? styles.signalGood : styles.signalBad}`}>
      <span>{isPositive ? '✓' : '✗'}</span>
      <span>{label}</span>
    </div>
  );
}