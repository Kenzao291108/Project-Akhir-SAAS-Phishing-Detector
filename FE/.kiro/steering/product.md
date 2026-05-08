# Product: Phishing Detector

Phishing Detector adalah aplikasi frontend SPA yang memungkinkan pengguna memeriksa apakah sebuah URL tergolong "Legitimate" (aman) atau "Phishing" (berbahaya). Aplikasi mengonsumsi ML_API eksternal untuk klasifikasi URL.

## Alur Utama
1. User memasukkan URL di URL_Input
2. Frontend memvalidasi format URL secara lokal
3. Frontend memanggil ML_API dengan URL sebagai parameter
4. Hasil klasifikasi ditampilkan di Result_Display

## Palet Warna
- Fresh / Primary: `#4ABDAC` (warna utama, indikator Legitimate)
- Vermillion / Accent: `#FC4A1A` (CTA, indikator Phishing)
- Sunshine: `#F7B733` (aksen sekunder)
- Clean / Background: `#DFDCE3`

## Arsitektur
Pure frontend SPA — tidak ada backend custom. Semua logika berjalan di browser dan berkomunikasi langsung ke ML_API eksternal.
