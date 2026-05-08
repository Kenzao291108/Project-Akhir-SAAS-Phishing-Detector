# Requirements Document

## Introduction

Phishing Detector adalah aplikasi frontend website yang memungkinkan pengguna untuk memeriksa apakah sebuah URL/link website tergolong "Legitimate" (aman) atau "Phishing" (berbahaya). Aplikasi ini mengonsumsi API eksternal yang mengandung model Machine Learning yang telah dilatih untuk mengklasifikasikan URL. Tampilan mengacu pada desain iLovePDF — clean, centered, dengan hero section dan input area yang jelas. Palet warna menggunakan Fresh (#4ABDAC), Vermillion (#FC4A1A), Sunshine (#F7B733), dan Clean (#DFDCE3).

## Glossary

- **Phishing_Detector**: Aplikasi frontend website yang menjadi subjek utama dokumen ini
- **User**: Pengguna akhir yang mengakses Phishing_Detector melalui browser
- **URL_Input**: Komponen input box tempat User memasukkan URL yang ingin diperiksa
- **ML_API**: API eksternal yang mengandung model Machine Learning terlatih untuk mengklasifikasikan URL sebagai Legitimate atau Phishing
- **Result_Display**: Komponen antarmuka yang menampilkan hasil klasifikasi dari ML_API
- **Navbar**: Komponen navigasi di bagian atas halaman
- **Hero_Section**: Bagian halaman yang menjelaskan fitur dan tujuan Phishing_Detector
- **Feature_Section**: Bagian halaman yang menampilkan fitur-fitur utama Phishing_Detector
- **Legitimate**: Klasifikasi yang menunjukkan bahwa URL aman dan bukan phishing
- **Phishing**: Klasifikasi yang menunjukkan bahwa URL berbahaya dan merupakan upaya phishing

---

## Requirements

### Requirement 1: Navigasi dan Struktur Halaman

**User Story:** Sebagai User, saya ingin melihat halaman yang terstruktur dengan baik dengan navigasi yang jelas, sehingga saya dapat memahami tujuan website dan menavigasinya dengan mudah.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menampilkan Navbar di bagian paling atas halaman yang berisi nama/logo aplikasi.
2. THE Phishing_Detector SHALL menampilkan Hero_Section di bawah Navbar yang berisi judul utama, deskripsi singkat tentang fungsi aplikasi, dan call-to-action menuju URL_Input.
3. THE Phishing_Detector SHALL menampilkan Feature_Section di bawah Hero_Section yang menjelaskan minimal 3 fitur atau keunggulan Phishing_Detector.
4. THE Phishing_Detector SHALL menggunakan warna #4ABDAC sebagai warna utama, #FC4A1A sebagai warna aksen/CTA, #F7B733 sebagai aksen sekunder, dan #DFDCE3 sebagai warna background/neutral.

---

### Requirement 2: Input URL

**User Story:** Sebagai User, saya ingin memasukkan URL ke dalam input box, sehingga saya dapat meminta sistem untuk memeriksa apakah URL tersebut aman atau berbahaya.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menampilkan URL_Input berupa text input box yang menerima string URL dari User.
2. THE Phishing_Detector SHALL menampilkan tombol "Cek URL" di samping atau di bawah URL_Input yang memicu proses pengecekan.
3. WHEN User menekan tombol "Cek URL" dengan URL_Input kosong, THE Phishing_Detector SHALL menampilkan pesan validasi yang meminta User untuk mengisi URL terlebih dahulu.
4. WHEN User menekan tombol "Cek URL" dengan URL_Input berisi string yang tidak memiliki format URL valid (tidak mengandung protokol http/https dan domain), THE Phishing_Detector SHALL menampilkan pesan validasi yang menginformasikan bahwa format URL tidak valid.
5. WHEN User menekan tombol "Cek URL" atau menekan tombol Enter pada keyboard saat URL_Input aktif, THE Phishing_Detector SHALL memulai proses pengecekan URL.

---

### Requirement 3: Pemanggilan ML API

**User Story:** Sebagai User, saya ingin sistem secara otomatis memanggil API untuk menganalisis URL yang saya masukkan, sehingga saya mendapatkan hasil klasifikasi tanpa perlu melakukan langkah tambahan.

#### Acceptance Criteria

1. WHEN User memulai proses pengecekan dengan URL yang valid, THE Phishing_Detector SHALL mengirimkan HTTP request ke ML_API dengan URL yang dimasukkan User sebagai parameter.
2. WHILE ML_API sedang memproses request, THE Phishing_Detector SHALL menampilkan indikator loading kepada User.
3. IF ML_API mengembalikan response dengan status HTTP 200, THEN THE Phishing_Detector SHALL meneruskan hasil klasifikasi ke Result_Display.
4. IF ML_API mengembalikan response dengan status HTTP selain 200, THEN THE Phishing_Detector SHALL menampilkan pesan error yang menginformasikan bahwa pengecekan gagal dan meminta User untuk mencoba kembali.
5. IF koneksi ke ML_API gagal atau timeout setelah 15 detik, THEN THE Phishing_Detector SHALL menampilkan pesan error koneksi dan menghentikan indikator loading.

---

### Requirement 4: Tampilan Hasil Pengecekan

**User Story:** Sebagai User, saya ingin melihat hasil pengecekan URL secara jelas dan mudah dipahami, sehingga saya dapat segera mengetahui apakah URL tersebut aman atau berbahaya.

#### Acceptance Criteria

1. WHEN ML_API mengembalikan klasifikasi "Legitimate", THE Result_Display SHALL menampilkan label "Legitimate" dengan warna hijau (#4ABDAC) disertai ikon atau indikator visual yang menunjukkan keamanan.
2. WHEN ML_API mengembalikan klasifikasi "Phishing", THE Result_Display SHALL menampilkan label "Phishing" dengan warna merah (#FC4A1A) disertai ikon atau indikator visual yang menunjukkan bahaya.
3. THE Result_Display SHALL menampilkan URL yang diperiksa bersama dengan hasil klasifikasinya.
4. WHEN hasil klasifikasi ditampilkan, THE Phishing_Detector SHALL menampilkan tombol "Cek URL Lain" yang mereset URL_Input dan Result_Display ke kondisi awal.

---

### Requirement 5: Aksesibilitas dan Responsivitas

**User Story:** Sebagai User, saya ingin mengakses Phishing_Detector dari berbagai perangkat dan ukuran layar, sehingga saya dapat menggunakannya dengan nyaman baik dari desktop maupun mobile.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menampilkan layout yang responsif dan dapat digunakan pada lebar layar minimal 320px hingga 1920px.
2. THE Phishing_Detector SHALL memastikan semua elemen interaktif (tombol, input) memiliki ukuran touch target minimal 44x44 piksel pada tampilan mobile.
3. THE Phishing_Detector SHALL memastikan semua gambar dan ikon non-dekoratif memiliki atribut alt text yang deskriptif.
4. THE Phishing_Detector SHALL memastikan rasio kontras warna teks terhadap background memenuhi standar minimal 4.5:1 untuk teks normal.
