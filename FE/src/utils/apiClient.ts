import type { URLCheckResponse } from '../types';

// URL Flask API — bisa di-override lewat environment variable
// Development : set VITE_ML_API_URL=http://127.0.0.1:5000 di file .env
// Production  : set ke URL server yang deploy Flask
const API_BASE = import.meta.env.VITE_ML_API_URL || 'http://127.0.0.1:5000';

/**
 * Kirim URL ke Flask API untuk dicek phishing/legitimate.
 * Memakai endpoint /predict (hybrid: URL + content analysis).
 *
 * @param url - URL yang sudah divalidasi format-nya
 * @returns Promise resolving to URLCheckResponse
 * @throws Error jika response bukan 200 atau request timeout
 */
export async function checkURL(url: string): Promise<URLCheckResponse> {
  const controller = new AbortController();
  // Timeout 30 detik — hybrid mode bisa lambat karena fetch konten
  const timeoutId = setTimeout(() => controller.abort(), 30_000);

  try {
    const response = await fetch(`${API_BASE}/predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url }),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      // Coba parse error message dari API
      let errMsg = `API error: ${response.status}`;
      try {
        const errBody = await response.json();
        if (errBody.message) errMsg = errBody.message;
      } catch {
        // ignore parse error
      }
      throw new Error(errMsg);
    }

    const data: URLCheckResponse = await response.json();
    return data;

  } catch (error) {
    clearTimeout(timeoutId);

    if (error instanceof Error) {
      if (error.name === 'AbortError') {
        throw new Error('Request timeout — server terlalu lama merespons. Coba lagi.');
      }
      // Network error (server mati, CORS, dll)
      if (error.message.includes('fetch') || error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Tidak bisa terhubung ke server. Pastikan Flask API sudah berjalan di port 5000.');
      }
    }
    throw error;
  }
}

/**
 * Cek URL-only tanpa fetch konten (cepat, ~15ms).
 * Gunakan ini untuk real-time preview saat mengetik.
 */
export async function checkURLFast(url: string): Promise<URLCheckResponse> {
  const controller = new AbortController();
  const timeoutId  = setTimeout(() => controller.abort(), 10_000);

  try {
    const response = await fetch(`${API_BASE}/predict/url-only`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);
    if (!response.ok) throw new Error(`API error: ${response.status}`);
    return await response.json() as URLCheckResponse;

  } catch (error) {
    clearTimeout(timeoutId);
    if (error instanceof Error && error.name === 'AbortError') {
      throw new Error('Request timeout');
    }
    throw error;
  }
}