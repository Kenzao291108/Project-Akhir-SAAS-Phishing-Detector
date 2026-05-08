import styles from './FeatureSection.module.css';

interface Feature {
  icon: string;
  title: string;
  description: string;
}

const features: Feature[] = [
  {
    icon: '🛡️',
    title: 'Deteksi Cepat',
    description: 'Analisis URL secara real-time menggunakan Machine Learning untuk hasil instan'
  },
  {
    icon: '🎯',
    title: 'Akurasi Tinggi',
    description: 'Model ML terlatih dengan dataset phishing terkini untuk deteksi yang akurat'
  },
  {
    icon: '✨',
    title: 'Mudah Digunakan',
    description: 'Interface sederhana dan intuitif - cukup paste URL dan dapatkan hasilnya'
  }
];

export default function FeatureSection() {
  return (
    <section className={styles.featureSection}>
      <div className={styles.container}>
        <header className={styles.sectionHeader}>
          <p className={styles.sectionEyebrow}>Fitur utama</p>
          <h2 className={styles.sectionTitle}>Dirancang untuk keamanan &amp; kenyamanan</h2>
          <p className={styles.sectionLead}>
            Cek URL dalam satu tempat — cepat, jelas, dan tanpa langkah rumit.
          </p>
        </header>
        <div className={styles.grid}>
          {features.map((feature, index) => (
            <div key={index} className={styles.card}>
              <div className={styles.icon} role="img" aria-label={feature.title}>
                {feature.icon}
              </div>
              <h3 className={styles.title}>{feature.title}</h3>
              <p className={styles.description}>{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
