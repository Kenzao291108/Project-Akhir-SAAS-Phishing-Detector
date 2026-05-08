import type { URLCheckHistoryItem } from '../types';

/**
 * Ekspor riwayat ke CSV lengkap dengan fitur-fitur penting untuk analisis data.
 *
 * Kolom yang dihasilkan (42 kolom total):
 *
 * [A] Identitas
 *   no, url, tanggal_waktu
 *
 * [B] Label & skor model (target variable untuk klasifikasi)
 *   label_numerik (0/1), label_teks, status_ui, risk_level,
 *   confidence_pct, skor_url, skor_konten, skor_final, metode_analisis
 *
 * [C] Fitur panjang URL
 *   url_length, domain_length, path_length
 *
 * [D] Fitur karakter khusus
 *   count_at, count_hyphen, count_dot, count_double_slash,
 *   count_percent, count_question, count_ampersand
 *
 * [E] Fitur struktur URL
 *   is_https, has_ip_address, subdomain_count, path_depth,
 *   has_port, query_length
 *
 * [F] Fitur domain & TLD
 *   suspicious_tld, legitimate_tld, digit_count_in_domain,
 *   digit_letter_ratio, tld_length
 *
 * [G] Fitur leksikal
 *   suspicious_keyword_count, domain_entropy, alpha_ratio,
 *   max_token_length, is_random_domain
 *
 * [H] Fitur brand
 *   is_known_brand, brand_impersonation, subdomain_has_brand
 *
 * [I] Fitur konten halaman (hanya jika layer 2 berjalan)
 *   has_login_form, form_action_external, has_favicon, title_brand_mismatch,
 *   has_copyright, external_script_ratio (approx), redirect_count,
 *   has_popup_js, iframe_count, dom_word_count, has_social_links,
 *   input_field_count, hidden_field_count, suspicious_js_count
 */
export function exportHistoryToCSV(history: URLCheckHistoryItem[]): void {
  if (history.length === 0) return;

  const rows: string[][] = [];

  // ── Header ────────────────────────────────────────────────
  rows.push([
    // [A] Identitas
    'no',
    'url',
    'tanggal_waktu',

    // [B] Label & skor
    'label_numerik',       // 1=phishing, 0=legitimate  ← target klasifikasi
    'label_teks',          // "phishing" / "legitimate"
    'status_ui',           // "PHISHING" / "MENCURIGAKAN" / "AMAN"
    'risk_level',          // "HIGH" / "MEDIUM" / "LOW"
    'confidence_pct',      // 0-100
    'skor_url',            // 0.00-1.00
    'skor_konten',         // 0.00-1.00 (kosong jika url-only)
    'skor_final',          // 0.00-1.00
    'metode_analisis',     // "url_only" / "hybrid" / dll

    // [C] Fitur panjang
    'url_length',
    'domain_length',
    'path_length',

    // [D] Fitur karakter khusus
    'count_at',
    'count_hyphen',
    'count_dot',
    'count_double_slash',
    'count_percent',
    'count_question',
    'count_ampersand',

    // [E] Fitur struktur URL
    'is_https',
    'has_ip_address',
    'subdomain_count',
    'path_depth',
    'has_port',
    'query_length',

    // [F] Fitur domain & TLD
    'suspicious_tld',
    'legitimate_tld',
    'digit_count_in_domain',
    'digit_letter_ratio',
    'tld_length',

    // [G] Fitur leksikal
    'suspicious_keyword_count',
    'domain_entropy',
    'alpha_ratio',
    'max_token_length',
    'is_random_domain',

    // [H] Fitur brand
    'is_known_brand',
    'brand_impersonation',
    'subdomain_has_brand',

    // [I] Fitur konten halaman
    'content_fetch_success',
    'has_login_form',
    'form_action_external',
    'has_favicon',
    'title_brand_mismatch',
    'has_copyright',
    'redirect_count',
    'has_popup_js',
    'iframe_count',
    'dom_word_count',
    'has_social_links',
    'input_field_count',
    'hidden_field_count',
    'suspicious_js_count',
  ]);

  // ── Data rows ─────────────────────────────────────────────
  history.forEach((item, index) => {
    const r   = item.result;
    const cs  = r.content_signals;
    const sc  = r.scores;
    const uf  = (r as any).url_features as Record<string, number> | undefined;

    const dateStr = formatDate(item.checkedAt);

    // label numerik: 1 = phishing/mencurigakan, 0 = aman
    const labelNum = r.status === 'AMAN' ? 0 : 1;
    const labelTxt = r.status === 'AMAN' ? 'legitimate' : 'phishing';

    // Fitur URL dari url_features jika ada, fallback ke derivasi dari URL
    const derived = deriveURLFeatures(item.url);
    const f = (key: string): string => {
      if (uf && uf[key] !== undefined) return String(uf[key]);
      const d = derived[key];
      return d !== undefined ? String(d) : '';
    };

    rows.push([
      // [A]
      String(index + 1),
      item.url,
      dateStr,

      // [B]
      String(labelNum),
      labelTxt,
      r.status,
      r.risk_level        ?? '',
      String(r.confidence),
      sc ? sc.url_score.toFixed(4)                                         : '',
      sc?.content_score != null ? sc.content_score.toFixed(4)             : '',
      sc ? sc.final_score.toFixed(4)                                       : '',
      r.decision_source   ?? '',

      // [C]
      f('url_length'), f('domain_length'), f('path_length'),

      // [D]
      f('count_at'), f('count_hyphen'), f('count_dot'),
      f('count_double_slash'), f('count_percent'),
      f('count_question'), f('count_ampersand'),

      // [E]
      f('is_https'), f('has_ip_address'), f('subdomain_count'),
      f('path_depth'), f('has_port'), f('query_length'),

      // [F]
      f('suspicious_tld'), f('legitimate_tld'), f('digit_count_in_domain'),
      f('digit_letter_ratio'), f('tld_length'),

      // [G]
      f('suspicious_keyword_count'), f('domain_entropy'), f('alpha_ratio'),
      f('max_token_length'), f('is_random_domain'),

      // [H]
      f('is_known_brand'), f('brand_impersonation'), f('subdomain_has_brand'),

      // [I]
      cs ? '1'                            : '0',
      cs ? (cs.has_login_form   ? '1':'0'): '',
      cs ? (cs.form_external    ? '1':'0'): '',
      cs ? (cs.has_favicon      ? '1':'0'): '',
      cs ? (cs.title_mismatch   ? '1':'0'): '',
      cs ? (cs.has_copyright    ? '1':'0'): '',
      cs ? String(cs.redirects)           : '',
      cs ? (cs.suspicious_js > 0 ? '1':'0'): '',
      '',   // iframe_count — tidak ada di content_signals frontend, diisi di batch script
      cs ? String(cs.word_count)          : '',
      cs ? (cs.has_social_links ? '1':'0'): '',
      '', '', // input_field_count, hidden_field_count — idem
      cs ? String(cs.suspicious_js)       : '',
    ]);
  });

  downloadCSV(rows, `phishing-history-${dateFilename()}.csv`);
}

// ── Helper: derivasi fitur URL dasar dari string URL ─────────
// Dipakai sebagai fallback jika url_features tidak ada di state
function deriveURLFeatures(url: string): Record<string, number | string> {
  try {
    const parsed = new URL(url);
    const domain = parsed.hostname.toLowerCase();
    const path   = parsed.pathname;
    const query  = parsed.search;

    const SUSPICIOUS_TLDS   = new Set(['.tk','.ml','.ga','.cf','.gq','.xyz','.top','.club','.work','.zip','.mov']);
    const LEGIT_TLDS        = new Set(['.com','.org','.net','.edu','.gov','.co.id','.ac.id']);
    const SUSPICIOUS_KW     = ['login','signin','verify','secure','account','update','banking',
                                'paypal','ebay','amazon','apple','microsoft','confirm','password',
                                'credential','wallet','support'];

    const domainParts   = domain.replace(/^www\./, '').split('.');
    const tld           = domainParts.length >= 2 ? '.' + domainParts[domainParts.length - 1] : '';
    const domainName    = domainParts.length >= 2 ? domainParts[domainParts.length - 2] : domainParts[0];
    const subdomainCnt  = Math.max(0, domainParts.length - 2);

    const digits        = (domainName.match(/\d/g) || []).length;
    const letters       = (domainName.match(/[a-z]/g) || []).length;
    const allLetters    = (url.match(/[a-zA-Z]/g) || []).length;
    const isIp          = /^(\d{1,3}\.){3}\d{1,3}$/.test(domain);

    const kwCount       = SUSPICIOUS_KW.filter(k => url.toLowerCase().includes(k)).length;
    const tokens        = url.split(/[/\-._?=&@]/);
    const maxToken      = Math.max(...tokens.map(t => t.length), 0);

    // Entropy Shannon domain
    const freq = [...domain].reduce((acc, c) => { acc[c] = (acc[c] || 0) + 1; return acc; }, {} as Record<string, number>);
    const ent  = Object.values(freq).reduce((s, n) => s - (n/domain.length) * Math.log2(n/domain.length), 0);

    return {
      url_length:               url.length,
      domain_length:            domain.length,
      path_length:              path.length,
      count_at:                 (url.match(/@/g) || []).length,
      count_hyphen:             (url.match(/-/g) || []).length,
      count_dot:                (url.match(/\./g) || []).length,
      count_double_slash:       Math.max(0, (url.match(/\/\//g) || []).length - 1),
      count_percent:            (url.match(/%/g) || []).length,
      count_question:           (url.match(/\?/g) || []).length,
      count_ampersand:          (url.match(/&/g) || []).length,
      is_https:                 parsed.protocol === 'https:' ? 1 : 0,
      has_ip_address:           isIp ? 1 : 0,
      subdomain_count:          subdomainCnt,
      path_depth:               path.split('/').filter(Boolean).length,
      has_port:                 parsed.port ? 1 : 0,
      query_length:             query.length,
      suspicious_tld:           SUSPICIOUS_TLDS.has(tld) ? 1 : 0,
      legitimate_tld:           LEGIT_TLDS.has(tld) || [...LEGIT_TLDS].some(t => domain.endsWith(t)) ? 1 : 0,
      digit_count_in_domain:    digits,
      digit_letter_ratio:       letters > 0 ? parseFloat((digits / letters).toFixed(4)) : 0,
      tld_length:               tld.length,
      suspicious_keyword_count: kwCount,
      domain_entropy:           parseFloat(ent.toFixed(4)),
      alpha_ratio:              parseFloat((allLetters / Math.max(url.length, 1)).toFixed(4)),
      max_token_length:         maxToken,
      is_random_domain:         '',  // tidak bisa dihitung di browser secara akurat
      is_known_brand:           '',  // tergantung KNOWN_BRANDS Python
      brand_impersonation:      '',
      subdomain_has_brand:      '',
    };
  } catch {
    return {};
  }
}

// ── Helper: format tanggal ────────────────────────────────────
function formatDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString('id-ID', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit', second: '2-digit',
  });
}

function dateFilename(): string {
  return new Date()
    .toLocaleDateString('id-ID', { day: '2-digit', month: '2-digit', year: 'numeric' })
    .replace(/\//g, '-');
}

// ── Helper: trigger download ──────────────────────────────────
function downloadCSV(rows: string[][], filename: string): void {
  const csvContent = rows
    .map(row =>
      row.map(cell => {
        const escaped = String(cell).replace(/"/g, '""');
        return /[,"\n\r]/.test(escaped) ? `"${escaped}"` : escaped;
      }).join(',')
    )
    .join('\r\n');

  const bom  = '\uFEFF';
  const blob = new Blob([bom + csvContent], { type: 'text/csv;charset=utf-8;' });
  const url  = URL.createObjectURL(blob);

  const link      = document.createElement('a');
  link.href       = url;
  link.download   = filename;
  link.style.display = 'none';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}