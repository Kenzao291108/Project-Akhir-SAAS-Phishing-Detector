import styles from './HeroSection.module.css';

export default function HeroSection() {
  const scrollToInput = () => {
    const inputSection = document.getElementById('url-input-section');
    if (inputSection) {
      inputSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <section id="beranda" className={styles.hero}>
      <div className={styles.container}>
        <h1 className={styles.title}>
          Periksa Keamanan URL dengan Teknologi Machine Learning
        </h1>
        <p className={styles.subtitle}>
          Masukkan URL yang ingin Anda periksa, dan sistem kami akan menganalisisnya menggunakan model ML terlatih untuk mendeteksi potensi phishing dalam hitungan detik.
        </p>
        <button 
          className={styles.ctaButton} 
          onClick={scrollToInput}
          aria-label="Mulai memeriksa URL"
        >
          Cek URL Sekarang
        </button>
      </div>
    </section>
  );
}
