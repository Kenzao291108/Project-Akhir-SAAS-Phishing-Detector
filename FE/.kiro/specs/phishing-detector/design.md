# Design Document

## Phishing Detector

---

## Overview

Phishing Detector adalah aplikasi frontend single-page (SPA) yang memungkinkan pengguna memeriksa keamanan sebuah URL menggunakan model Machine Learning melalui API eksternal. Aplikasi ini dibangun dengan pendekatan minimalis dan clean mengacu pada desain iLovePDF — centered layout, hero section yang informatif, dan area input yang menonjol.

Alur utama aplikasi:
1. User membuka halaman → melihat Hero Section dan input area
2. User memasukkan URL → klik "Cek URL" atau tekan Enter
3. Frontend memvalidasi format URL secara lokal
4. Frontend memanggil ML_API dengan URL sebagai parameter
5. Hasil klasifikasi ditampilkan dengan visual yang jelas (Legitimate / Phishing)

---

## Architecture

Aplikasi ini adalah **pure frontend** — tidak ada backend custom. Semua logika berjalan di browser dan berkomunikasi langsung ke ML_API eksternal.

```mermaid
graph TD
    A[User Browser] -->|Input URL| B[URL Validator]
    B -->|Valid URL| C[API Client]
    B -->|Invalid| D[Validation Error UI]
    C -->|HTTP Request| E[ML_API External]
    E -->|200 OK + result| F[Result Display]
    E -->|Error / Timeout| G[Error UI]
    C -->|Loading state| H[Loading Indicator]
```

**Stack yang digunakan:**
- React 18 + Vite (sebagai build tool)
- CSS Modules atau Tailwind CSS untuk styling
- Fetch API / Axios untuk HTTP request ke ML_API
- CSS Custom Properties untuk color palette

---

## Components and Interfaces

### 1. Navbar
- Menampilkan nama/logo aplikasi di kiri
- Sticky di atas halaman
- Background: `#4ABDAC` atau putih dengan border bawah

### 2. Hero Section
- Judul utama (h1): deskripsi singkat tujuan aplikasi
- Subtitle: penjelasan cara kerja
- CTA button yang scroll ke URL_Input area
- Background: gradient atau solid `#DFDCE3`

### 3. URL Input Area
- Text input box untuk URL
- Tombol "Cek URL" (warna `#FC4A1A`)
- Mendukung submit via Enter key
- Menampilkan pesan validasi inline di bawah input

### 4. Loading Indicator
- Spinner atau animated dots
- Muncul saat request ke ML_API sedang berjalan
- Menggantikan / overlay area Result_Display

### 5. Result Display
- Card/panel yang muncul setelah hasil diterima
- Menampilkan URL yang diperiksa
- Label hasil: "Legitimate" (`#4ABDAC`) atau "Phishing" (`#FC4A1A`)
- Ikon visual: centang hijau / tanda bahaya merah
- Tombol "Cek URL Lain" untuk reset

### 6. Feature Section
- Grid 3 kolom (desktop) / 1 kolom (mobile)
- Minimal 3 feature card dengan ikon, judul, dan deskripsi singkat

### 7. Error Display
- Inline message di bawah input atau toast notification
- Pesan error API (non-200) dan koneksi timeout

---

## Data Models

### URLCheckRequest
```typescript
interface URLCheckRequest {
  url: string; // URL yang akan diperiksa, sudah divalidasi format-nya
}
```

### URLCheckResponse
```typescript
interface URLCheckResponse {
  result: "Legitimate" | "Phishing";
  // field tambahan dari ML_API (confidence score, dll) — opsional
}
```

### AppState
```typescript
type AppState =
  | { status: "idle" }
  | { status: "loading"; url: string }
  | { status: "success"; url: string; result: "Legitimate" | "Phishing" }
  | { status: "error"; message: string };
```

### ValidationResult
```typescript
interface ValidationResult {
  valid: boolean;
  error?: "empty" | "invalid_format";
}
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: String kosong dan whitespace selalu ditolak validasi

*For any* string yang kosong atau hanya terdiri dari karakter whitespace (spasi, tab, newline), fungsi `validateURL()` SHALL mengembalikan `{ valid: false, error: "empty" }`.

**Validates: Requirements 2.3**

### Property 2: Validasi URL konsisten dengan keberadaan protokol dan domain

*For any* string input, `validateURL()` SHALL mengembalikan `valid: true` jika dan hanya jika string tersebut mengandung protokol `http://` atau `https://` diikuti struktur domain yang valid — dan `valid: false` untuk semua string lainnya.

**Validates: Requirements 2.4**

### Property 3: Response sukses menampilkan URL dan hasil klasifikasi

*For any* URL valid dan response ML_API dengan status 200 yang mengandung klasifikasi `"Legitimate"` atau `"Phishing"`, Result_Display SHALL menampilkan URL yang diperiksa dan label klasifikasi yang diterima dari API.

**Validates: Requirements 3.3, 4.3**

### Property 4: Response non-200 selalu menghasilkan error state

*For any* HTTP status code selain 200 yang dikembalikan ML_API, state aplikasi SHALL berubah ke `error` dan loading indicator SHALL berhenti.

**Validates: Requirements 3.4**

### Property 5: Warna label hasil sesuai klasifikasi

*For any* klasifikasi yang dikembalikan ML_API, jika result adalah `"Legitimate"` maka label SHALL ditampilkan dengan warna `#4ABDAC`, dan jika result adalah `"Phishing"` maka label SHALL ditampilkan dengan warna `#FC4A1A` — tidak ada klasifikasi yang ditampilkan dengan warna yang salah.

**Validates: Requirements 4.1, 4.2**

### Property 6: Reset selalu mengembalikan ke state idle

*For any* state aplikasi (`success` atau `error` dengan data apapun), aksi reset (klik "Cek URL Lain") SHALL menghasilkan state `idle` dengan URL_Input bernilai string kosong.

**Validates: Requirements 4.4**

---

## Error Handling

| Skenario | Penanganan |
|---|---|
| Input kosong | Pesan validasi inline: "Masukkan URL terlebih dahulu" |
| Format URL tidak valid | Pesan validasi inline: "Format URL tidak valid. Contoh: https://example.com" |
| ML_API response non-200 | Pesan error: "Pengecekan gagal. Silakan coba kembali." |
| Koneksi gagal / timeout (>15 detik) | Pesan error: "Koneksi gagal. Periksa koneksi internet Anda." + hentikan loading |
| Response tidak terduga (format salah) | Pesan error: "Terjadi kesalahan. Silakan coba kembali." |

Semua error ditampilkan secara inline (di bawah input atau di area result), bukan alert/popup, agar tidak mengganggu UX.

---

## Testing Strategy

### Unit Tests (Example-Based)

Fokus pada fungsi validasi URL dan logika state:

- `validateURL("")` → `{ valid: false, error: "empty" }`
- `validateURL("   ")` → `{ valid: false, error: "empty" }`
- `validateURL("google.com")` → `{ valid: false, error: "invalid_format" }`
- `validateURL("https://google.com")` → `{ valid: true }`
- `validateURL("http://sub.domain.co.id/path?q=1")` → `{ valid: true }`
- State transition: idle → loading → success
- State transition: idle → loading → error
- Reset dari success → idle
- Reset dari error → idle

### Property-Based Tests

Menggunakan library **fast-check** dengan **Vitest** (bawaan Vite) dengan minimum 100 iterasi per property.

Setiap test diberi tag komentar dengan format:
`// Feature: phishing-detector, Property {N}: {property_text}`

**Property 1 — Empty/Whitespace Validation**
- Generator: `fc.oneof(fc.constant(""), fc.stringOf(fc.constantFrom(" ", "\t", "\n")))`
- Verifikasi: `validateURL(input).valid === false && error === "empty"`

**Property 2 — URL Format Validation**
- Generator dua sisi:
  - Invalid: string acak tanpa `http://` atau `https://` prefix
  - Valid: `fc.webUrl()` dari fast-check
- Verifikasi: valid ↔ mengandung protokol + domain

**Property 3 — Success Response Display**
- Generator: `fc.webUrl()` × `fc.constantFrom("Legitimate", "Phishing")`
- Mock fetch dengan response 200 + result acak
- Verifikasi: URL dan result muncul di Result_Display

**Property 4 — Non-200 Error State**
- Generator: `fc.integer({ min: 400, max: 599 })` untuk status code
- Mock fetch dengan status code acak non-200
- Verifikasi: state === `error`, loading berhenti

**Property 5 — Classification Color**
- Generator: `fc.constantFrom("Legitimate", "Phishing")`
- Render Result_Display dengan result acak
- Verifikasi: warna CSS sesuai mapping (Legitimate → `#4ABDAC`, Phishing → `#FC4A1A`)

**Property 6 — Reset to Idle**
- Generator: state `success` atau `error` dengan data acak
- Trigger reset action
- Verifikasi: state === `idle`, input === `""`

### Integration Tests

- Kirim request ke ML_API dengan URL valid → verifikasi response 200 dan format response
- Simulasi timeout → verifikasi loading berhenti dan pesan error muncul

### Accessibility Tests (Manual)

- Semua elemen interaktif dapat diakses via keyboard
- Screen reader dapat membaca label hasil klasifikasi
- Kontras warna memenuhi WCAG 4.5:1 untuk teks normal
- Touch target ≥ 44×44px pada viewport mobile (320px)
