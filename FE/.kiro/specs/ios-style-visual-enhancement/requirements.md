# Requirements Document

## Introduction

iOS-style Visual Enhancement adalah fitur peningkatan visual untuk aplikasi Phishing Detector yang sudah ada. Fitur ini bertujuan untuk menghadirkan tampilan modern bergaya iOS dengan efek frosted glass/glassmorphism, blending warna yang lebih baik, dan elemen dekoratif background yang subtle. Peningkatan ini fokus pada aspek visual/styling tanpa mengubah struktur layout atau fungsionalitas yang sudah ada.

## Glossary

- **Phishing_Detector**: Aplikasi frontend website yang menjadi target enhancement visual
- **Glassmorphism**: Efek visual yang meniru frosted glass dengan backdrop blur, semi-transparent background, dan border subtle
- **Backdrop_Blur**: Efek CSS yang mengaburkan konten di belakang elemen (backdrop-filter: blur)
- **Decorative_Icon**: Elemen visual background berupa ikon shield, virus, atau fraud yang bersifat dekoratif dan tidak interaktif
- **Navbar**: Komponen navigasi di bagian atas halaman yang akan ditransformasi dengan glassmorphism effect
- **Card_Component**: Komponen berbasis card seperti Result_Display, Feature_Section cards, dan URL_Input area
- **Color_Gradient**: Transisi warna yang smooth menggunakan CSS gradients untuk blending warna palette yang lebih baik
- **iOS_Design_System**: Sistem desain visual yang mengacu pada iOS dengan karakteristik rounded corners, blur effects, dan semi-transparency

---

## Requirements

### Requirement 1: Glassmorphism Effect pada Navbar

**User Story:** Sebagai User, saya ingin melihat Navbar dengan efek frosted glass modern seperti iOS, sehingga tampilan aplikasi terasa lebih premium dan contemporary.

#### Acceptance Criteria

1. THE Navbar SHALL menerapkan backdrop-filter blur dengan nilai minimal 10px untuk menciptakan frosted glass effect.
2. THE Navbar SHALL menggunakan background semi-transparent dengan opacity antara 0.7 hingga 0.9.
3. THE Navbar SHALL memiliki border-radius pada bagian bawah dengan nilai minimal 12px untuk rounded corner effect.
4. THE Navbar SHALL menampilkan subtle border dengan opacity rendah (0.1-0.3) untuk memberikan depth visual.
5. WHEN User melakukan scroll pada halaman, THE Navbar SHALL mempertahankan glassmorphism effect dengan backdrop blur tetap aktif.

---

### Requirement 2: Card Components dengan Glassmorphism

**User Story:** Sebagai User, saya ingin melihat komponen card (URL Input, Result Display, Feature cards) dengan efek glass modern, sehingga tampilan lebih cohesive dengan design system iOS.

#### Acceptance Criteria

1. THE URL_Input area SHALL menerapkan glassmorphism effect dengan backdrop-filter blur minimal 8px dan background semi-transparent.
2. THE Result_Display SHALL menerapkan glassmorphism effect dengan backdrop-filter blur minimal 10px dan background semi-transparent.
3. THE Feature_Section cards SHALL menerapkan glassmorphism effect dengan backdrop-filter blur minimal 8px dan background semi-transparent.
4. THE Card_Component SHALL memiliki border-radius minimal 16px untuk rounded corner effect.
5. THE Card_Component SHALL menampilkan subtle box-shadow dengan blur radius 20-40px dan opacity rendah untuk floating effect.

---

### Requirement 3: Enhanced Color Blending dengan Gradients

**User Story:** Sebagai User, saya ingin melihat warna aplikasi (#4ABDAC, #FC4A1A, #F7B733, #DFDCE3) yang di-blend dengan lebih baik menggunakan gradients, sehingga transisi warna terasa lebih smooth dan modern.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menerapkan background gradient pada Hero_Section yang memblend minimal 2 warna dari palette (#4ABDAC, #F7B733, #DFDCE3) dengan smooth transition.
2. THE Phishing_Detector SHALL menerapkan gradient overlay pada background utama aplikasi yang memblend warna palette dengan opacity rendah (0.1-0.3).
3. WHEN Result_Display menampilkan hasil "Legitimate", THE background gradient SHALL memblend warna #4ABDAC dengan warna palette lainnya.
4. WHEN Result_Display menampilkan hasil "Phishing", THE background gradient SHALL memblend warna #FC4A1A dengan warna palette lainnya.
5. THE Color_Gradient SHALL menggunakan linear-gradient atau radial-gradient dengan minimal 2 color stops untuk smooth blending.

---

### Requirement 4: Decorative Background Icons

**User Story:** Sebagai User, saya ingin melihat elemen dekoratif background berupa ikon security-related (shield, virus, fraud) yang subtle, sehingga tampilan lebih modern dan kontekstual dengan tema phishing detection.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menampilkan minimal 3 Decorative_Icon di background halaman dengan tema security (shield, virus, fraud icons).
2. THE Decorative_Icon SHALL memiliki opacity rendah (0.05-0.15) agar tidak mengganggu konten utama.
3. THE Decorative_Icon SHALL diposisikan secara absolute atau fixed dengan z-index lebih rendah dari konten utama.
4. THE Decorative_Icon SHALL memiliki ukuran bervariasi antara 80px hingga 200px untuk visual hierarchy.
5. THE Decorative_Icon SHALL menggunakan warna dari palette aplikasi (#4ABDAC, #FC4A1A, #F7B733) dengan opacity rendah.
6. THE Decorative_Icon SHALL bersifat non-interaktif dan tidak memiliki event handler (pointer-events: none).

---

### Requirement 5: Responsive Glassmorphism dan Performance

**User Story:** Sebagai User, saya ingin glassmorphism effect tetap berfungsi dengan baik di berbagai perangkat dan browser, sehingga pengalaman visual konsisten tanpa mengorbankan performance.

#### Acceptance Criteria

1. THE Phishing_Detector SHALL menerapkan glassmorphism effect yang kompatibel dengan browser modern (Chrome, Firefox, Safari, Edge versi terbaru).
2. IF browser tidak mendukung backdrop-filter, THEN THE Phishing_Detector SHALL menampilkan fallback dengan solid background color yang semi-transparent.
3. THE Phishing_Detector SHALL mempertahankan glassmorphism effect pada viewport dengan lebar minimal 320px hingga 1920px.
4. THE Decorative_Icon SHALL menggunakan CSS transform untuk positioning agar tidak memicu layout reflow.
5. WHEN viewport width kurang dari 768px, THE Decorative_Icon SHALL dikurangi jumlahnya atau opacity-nya untuk menghindari visual clutter pada mobile.

---

### Requirement 6: Enhanced Visual Hierarchy dengan Shadows dan Borders

**User Story:** Sebagai User, saya ingin melihat depth dan hierarchy visual yang lebih jelas melalui penggunaan shadows dan borders yang subtle, sehingga elemen penting lebih menonjol.

#### Acceptance Criteria

1. THE Card_Component SHALL menampilkan box-shadow dengan multiple layers (minimal 2 shadow values) untuk depth effect.
2. THE Card_Component SHALL memiliki subtle border dengan opacity 0.1-0.2 dan warna putih atau warna palette.
3. WHEN User melakukan hover pada interactive Card_Component, THE box-shadow SHALL meningkat intensitasnya untuk hover feedback.
4. THE Navbar SHALL menampilkan bottom shadow yang subtle untuk memisahkan dari konten di bawahnya.
5. THE Result_Display SHALL menampilkan inner glow effect menggunakan inset box-shadow dengan warna sesuai klasifikasi (Legitimate: #4ABDAC, Phishing: #FC4A1A).

