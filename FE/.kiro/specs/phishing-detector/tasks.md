# Implementation Plan: Phishing Detector

## Overview

Implementasi frontend SPA Phishing Detector menggunakan React 18 + Vite, CSS Modules, dan Axios/Fetch API. Pendekatan incremental: mulai dari struktur proyek dan tipe data, lalu komponen UI satu per satu, kemudian logika API, dan terakhir wiring semua komponen menjadi aplikasi yang berfungsi penuh.

## Tasks

- [x] 1. Setup struktur proyek dan tipe data inti
  - Inisialisasi proyek Vite + React 18 + TypeScript
  - Buat file `src/types.ts` berisi interface `URLCheckRequest`, `URLCheckResponse`, `ValidationResult`, dan union type `AppState`
  - Buat CSS custom properties untuk color palette (`#4ABDAC`, `#FC4A1A`, `#F7B733`, `#DFDCE3`) di `src/index.css`
  - Setup Vitest dan fast-check sebagai dev dependencies
  - _Requirements: 1.4_

- [x] 2. Implementasi fungsi validasi URL
  - [x] 2.1 Buat fungsi `validateURL(input: string): ValidationResult` di `src/utils/validateURL.ts`
    - Return `{ valid: false, error: "empty" }` untuk string kosong atau whitespace
    - Return `{ valid: false, error: "invalid_format" }` untuk string tanpa protokol `http://`/`https://` dan domain valid
    - Return `{ valid: true }` untuk URL yang valid
    - _Requirements: 2.3, 2.4_

  - [x] 2.2 Tulis unit tests untuk `validateURL`
    - Test: `""` → `{ valid: false, error: "empty" }`
    - Test: `"   "` → `{ valid: false, error: "empty" }`
    - Test: `"google.com"` → `{ valid: false, error: "invalid_format" }`
    - Test: `"https://google.com"` → `{ valid: true }`
    - Test: `"http://sub.domain.co.id/path?q=1"` → `{ valid: true }`
    - _Requirements: 2.3, 2.4_

  - [x] 2.3 Tulis property test untuk Property 1: String kosong dan whitespace selalu ditolak
    - **Property 1: String kosong dan whitespace selalu ditolak validasi**
    - **Validates: Requirements 2.3**
    - Generator: `fc.oneof(fc.constant(""), fc.stringOf(fc.constantFrom(" ", "\t", "\n")))`
    - Verifikasi: `result.valid === false && result.error === "empty"`

  - [x] 2.4 Tulis property test untuk Property 2: Validasi URL konsisten dengan protokol dan domain
    - **Property 2: Validasi URL konsisten dengan keberadaan protokol dan domain**
    - **Validates: Requirements 2.4**
    - Generator dua sisi: string acak tanpa protokol (invalid) dan `fc.webUrl()` (valid)
    - Verifikasi: `valid` ↔ mengandung protokol + domain

- [x] 3. Checkpoint — Pastikan semua tests validasi lulus
  - Pastikan semua tests lulus, tanyakan kepada user jika ada pertanyaan.

- [x] 4. Implementasi API client
  - [x] 4.1 Buat fungsi `checkURL(url: string): Promise<URLCheckResponse>` di `src/utils/apiClient.ts`
    - Kirim HTTP request ke ML_API dengan URL sebagai parameter
    - Throw error jika status bukan 200
    - Implementasi timeout 15 detik menggunakan `AbortController`
    - _Requirements: 3.1, 3.3, 3.4, 3.5_

  - [x] 4.2 Tulis unit tests untuk `apiClient`
    - Test: response 200 dengan result valid → resolve dengan `URLCheckResponse`
    - Test: response 404 → reject dengan error
    - Test: response 500 → reject dengan error
    - Test: simulasi timeout → reject dengan error koneksi
    - _Requirements: 3.3, 3.4, 3.5_

  - [x] 4.3 Tulis property test untuk Property 4: Response non-200 selalu menghasilkan error state
    - **Property 4: Response non-200 selalu menghasilkan error state**
    - **Validates: Requirements 3.4**
    - Generator: `fc.integer({ min: 400, max: 599 })` untuk status code
    - Mock fetch dengan status code acak non-200
    - Verifikasi: fungsi melempar error (promise rejected)

- [x] 5. Implementasi state management dengan custom hook
  - [x] 5.1 Buat custom hook `usePhishingDetector` di `src/hooks/usePhishingDetector.ts`
    - Kelola `AppState` (idle, loading, success, error)
    - Expose fungsi `checkURL(url: string)` yang menjalankan validasi → API call → update state
    - Expose fungsi `reset()` yang mengembalikan state ke `idle` dan mengosongkan input
    - _Requirements: 2.3, 2.4, 3.1, 3.2, 3.4, 3.5, 4.4_

  - [x] 5.2 Tulis unit tests untuk state transitions
    - Test: idle → loading → success
    - Test: idle → loading → error (API non-200)
    - Test: idle → loading → error (timeout)
    - Test: reset dari success → idle
    - Test: reset dari error → idle
    - _Requirements: 3.2, 3.4, 3.5, 4.4_

  - [x] 5.3 Tulis property test untuk Property 6: Reset selalu mengembalikan ke state idle
    - **Property 6: Reset selalu mengembalikan ke state idle**
    - **Validates: Requirements 4.4**
    - Generator: state `success` atau `error` dengan data acak
    - Trigger `reset()`, verifikasi: state === `idle`, inputValue === `""`

- [x] 6. Checkpoint — Pastikan semua tests logika lulus
  - Pastikan semua tests lulus, tanyakan kepada user jika ada pertanyaan.

- [x] 7. Implementasi komponen Navbar
  - Buat `src/components/Navbar/Navbar.tsx` dan `Navbar.module.css`
  - Tampilkan nama/logo aplikasi di kiri
  - Sticky positioning, background `#4ABDAC` atau putih dengan border bawah
  - _Requirements: 1.1_

- [x] 8. Implementasi komponen Hero Section
  - Buat `src/components/HeroSection/HeroSection.tsx` dan `HeroSection.module.css`
  - Tampilkan h1 judul utama, subtitle deskripsi cara kerja, dan CTA button yang scroll ke URL input area
  - Background: `#DFDCE3` atau gradient
  - _Requirements: 1.2_

- [x] 9. Implementasi komponen Feature Section
  - Buat `src/components/FeatureSection/FeatureSection.tsx` dan `FeatureSection.module.css`
  - Grid 3 kolom (desktop) / 1 kolom (mobile) dengan minimal 3 feature card
  - Setiap card berisi ikon, judul, dan deskripsi singkat
  - _Requirements: 1.3_

- [x] 10. Implementasi komponen URL Input Area
  - Buat `src/components/URLInput/URLInput.tsx` dan `URLInput.module.css`
  - Text input box untuk URL dengan tombol "Cek URL" (warna `#FC4A1A`)
  - Mendukung submit via Enter key (onKeyDown handler)
  - Tampilkan pesan validasi inline di bawah input
  - Touch target minimal 44×44px untuk tombol dan input
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 5.2_

- [x] 11. Implementasi komponen Loading Indicator
  - Buat `src/components/LoadingIndicator/LoadingIndicator.tsx` dan `LoadingIndicator.module.css`
  - Spinner atau animated dots yang muncul saat status `loading`
  - _Requirements: 3.2_

- [x] 12. Implementasi komponen Result Display
  - [x] 12.1 Buat `src/components/ResultDisplay/ResultDisplay.tsx` dan `ResultDisplay.module.css`
    - Tampilkan URL yang diperiksa
    - Label "Legitimate" dengan warna `#4ABDAC` + ikon centang hijau
    - Label "Phishing" dengan warna `#FC4A1A` + ikon tanda bahaya merah
    - Tombol "Cek URL Lain" untuk reset
    - Atribut `alt` deskriptif untuk semua ikon
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.3_

  - [x] 12.2 Tulis property test untuk Property 5: Warna label hasil sesuai klasifikasi
    - **Property 5: Warna label hasil sesuai klasifikasi**
    - **Validates: Requirements 4.1, 4.2**
    - Generator: `fc.constantFrom("Legitimate", "Phishing")`
    - Render `ResultDisplay` dengan result acak, verifikasi warna CSS sesuai mapping

  - [x] 12.3 Tulis property test untuk Property 3: Response sukses menampilkan URL dan hasil klasifikasi
    - **Property 3: Response sukses menampilkan URL dan hasil klasifikasi**
    - **Validates: Requirements 3.3, 4.3**
    - Generator: `fc.webUrl()` × `fc.constantFrom("Legitimate", "Phishing")`
    - Render `ResultDisplay`, verifikasi URL dan label klasifikasi tampil di DOM

- [x] 13. Implementasi komponen Error Display
  - Buat `src/components/ErrorDisplay/ErrorDisplay.tsx` dan `ErrorDisplay.module.css`
  - Tampilkan pesan error inline (non-200, timeout, format tidak terduga)
  - _Requirements: 3.4, 3.5_

- [x] 14. Wiring semua komponen di App
  - [x] 14.1 Integrasikan semua komponen di `src/App.tsx`
    - Gunakan `usePhishingDetector` hook untuk state management
    - Render Navbar, HeroSection, URLInput (dengan state dan handler dari hook), LoadingIndicator, ResultDisplay/ErrorDisplay, FeatureSection
    - Pastikan scroll CTA dari HeroSection menuju URLInput area berfungsi
    - _Requirements: 1.1, 1.2, 1.3, 2.5, 3.1, 3.2_

  - [x] 14.2 Implementasi responsivitas layout
    - Pastikan layout responsif dari 320px hingga 1920px menggunakan CSS Modules dan media queries
    - Verifikasi grid FeatureSection: 3 kolom (desktop) / 1 kolom (mobile)
    - _Requirements: 5.1, 5.2_

- [x] 15. Final checkpoint — Pastikan semua tests lulus
  - Pastikan semua tests lulus, tanyakan kepada user jika ada pertanyaan.

## Notes

- Tasks bertanda `*` bersifat opsional dan dapat dilewati untuk MVP yang lebih cepat
- Setiap task mereferensikan requirements spesifik untuk traceability
- Property tests menggunakan fast-check dengan minimum 100 iterasi per property
- Setiap property test diberi komentar: `// Feature: phishing-detector, Property {N}: {property_text}`
- Semua error ditampilkan inline, bukan alert/popup
