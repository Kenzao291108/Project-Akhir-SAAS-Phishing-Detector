import { useEffect, useState } from 'react';
import type { AppState, DetectionResult, URLCheckHistoryItem, URLCheckResponse } from '../types';
import { validateURL } from '../utils/validateURL';
import { checkURL } from '../utils/apiClient';

const HISTORY_STORAGE_KEY = 'urlCheckHistory';
const MAX_HISTORY_ITEMS   = 50;

interface UsePhishingDetectorReturn {
  state:             AppState;
  inputValue:        string;
  setInputValue:     (value: string) => void;
  checkURL:          (url: string) => Promise<void>;
  reset:             () => void;
  history:           URLCheckHistoryItem[];
  clearHistory:      () => void;
  deleteHistoryItem: (url: string, checkedAt: string) => void;
}

/**
 * Map response dari Flask API ke DetectionResult yang dipakai UI.
 *
 * Konversi:
 *   label="legitimate" + risk_level="LOW"    → status="AMAN"
 *   label="phishing"   + risk_level="MEDIUM"  → status="MENCURIGAKAN"
 *   label="phishing"   + risk_level="HIGH"    → status="PHISHING"
 */
function mapAPIResponse(data: URLCheckResponse): DetectionResult {
  let status: DetectionResult['status'];

  if (data.label === 'legitimate') {
    status = 'AMAN';
  } else if (data.risk_level === 'MEDIUM') {
    status = 'MENCURIGAKAN';
  } else {
    status = 'PHISHING';
  }

  // Confidence: konversi dari string "94.3%" ke number 94
  const confidenceNum = Math.round(
    parseFloat(data.confidence.replace('%', ''))
  );

  // Explanation berdasarkan status + decision source
  let explanation = '';
  if (status === 'AMAN') {
    const src = data.decision_source === 'hybrid'
      ? 'Analisis URL dan konten halaman tidak menunjukkan indikasi phishing.'
      : 'Tidak ditemukan indikasi phishing pada URL ini.';
    explanation = src;
  } else if (status === 'MENCURIGAKAN') {
    explanation = 'URL ini memiliki beberapa indikator mencurigakan. Harap berhati-hati.';
  } else {
    explanation = buildPhishingExplanation(data);
  }

  return {
    status,
    confidence:      confidenceNum,
    explanation,
    risk_level:      data.risk_level,
    decision_source: data.decision_source,
    scores:          data.scores,
    content_signals: data.content_signals,
  };
}

function buildPhishingExplanation(data: URLCheckResponse): string {
  const signals: string[] = [];

  if (data.content_signals) {
    const cs = data.content_signals;
    if (cs.form_external)  signals.push('form login mengirim data ke domain lain');
    if (cs.title_mismatch) signals.push('judul halaman tidak sesuai domain');
    if (!cs.has_favicon)   signals.push('tidak ada favicon');
    if (!cs.has_copyright) signals.push('tidak ada informasi copyright');
    if (cs.suspicious_js > 0) signals.push(`${cs.suspicious_js} pola JavaScript mencurigakan`);
    if (cs.redirects > 2)  signals.push(`${cs.redirects} kali redirect`);
  }

  if (signals.length > 0) {
    return `URL ini terindikasi phishing: ${signals.join(', ')}.`;
  }
  return 'URL ini terindikasi sebagai situs phishing berdasarkan analisis pola URL.';
}

export function usePhishingDetector(): UsePhishingDetectorReturn {
  const [state, setState]           = useState<AppState>({ status: 'idle' });
  const [inputValue, setInputValue] = useState('');
  const [history, setHistory]       = useState<URLCheckHistoryItem[]>(() => {
    if (typeof window === 'undefined') return [];

    const raw = window.localStorage.getItem(HISTORY_STORAGE_KEY);
    if (!raw) return [];

    try {
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) return [];

      return parsed.filter((item): item is URLCheckHistoryItem =>
        typeof item === 'object' &&
        item !== null &&
        typeof item.url === 'string' &&
        typeof item.result === 'object' &&
        item.result !== null &&
        ['AMAN', 'MENCURIGAKAN', 'PHISHING'].includes(item.result.status) &&
        typeof item.result.confidence === 'number' &&
        typeof item.result.explanation === 'string' &&
        typeof item.checkedAt === 'string'
      );
    } catch {
      return [];
    }
  });

  // Sync history ke localStorage
  useEffect(() => {
    if (typeof window === 'undefined') return;
    window.localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(history));
  }, [history]);

  const appendToHistory = (url: string, result: DetectionResult) => {
    setHistory((prev) => {
      const entry: URLCheckHistoryItem = {
        url,
        result,
        checkedAt: new Date().toISOString(),
      };
      const withoutDup = prev.filter((item) => item.url !== url);
      return [entry, ...withoutDup].slice(0, MAX_HISTORY_ITEMS);
    });
  };

  const runCheck = async (url: string): Promise<void> => {
    // Validasi format URL
    const validation = validateURL(url);
    if (!validation.valid) {
      const msg = validation.error === 'empty'
        ? 'Masukkan URL terlebih dahulu'
        : 'Format URL tidak valid. Contoh: https://example.com';
      setState({ status: 'error', message: msg });
      return;
    }

    setState({ status: 'loading', url });

    try {
      const data    = await checkURL(url);
      const result  = mapAPIResponse(data);

      setState({ status: 'success', url, result });
      appendToHistory(url, result);

    } catch (error) {
      const msg = error instanceof Error
        ? error.message
        : 'Terjadi kesalahan tidak diketahui.';
      setState({ status: 'error', message: msg });
    }
  };

  const reset = (): void => {
    setState({ status: 'idle' });
    setInputValue('');
  };

  const clearHistory = (): void => setHistory([]);

  // Hapus satu item berdasarkan kombinasi url + checkedAt (unique key)
  const deleteHistoryItem = (url: string, checkedAt: string): void => {
    setHistory((prev) =>
      prev.filter((item) => !(item.url === url && item.checkedAt === checkedAt))
    );
  };

  return {
    state,
    inputValue,
    setInputValue,
    checkURL:          runCheck,
    reset,
    history,
    clearHistory,
    deleteHistoryItem,
  };
}