import { useEffect, useState } from 'react';
import Navbar from './components/Navbar/Navbar';
import HeroSection from './components/HeroSection/HeroSection';
import { URLInput } from './components/URLInput/URLInput';
import LoadingIndicator from './components/LoadingIndicator/LoadingIndicator';
import { ResultDisplay } from './components/ResultDisplay/ResultDisplay';
import { ErrorDisplay } from './components/ErrorDisplay/ErrorDisplay';
import FeatureSection from './components/FeatureSection/FeatureSection';
import { CursorTrail } from './components/CursorTrail/CursorTrail';
import { usePhishingDetector } from './hooks/usePhishingDetector';
import { exportHistoryToCSV } from './utils/exportCSV';
import styles from './App.module.css';

type MainView = 'check' | 'history';

function AnimatedStat({ label, suffix, target }: { label: string; suffix?: string; target: number }) {
  const [value, setValue] = useState(0);

  useEffect(() => {
    let rafId = 0;
    const duration = 1400;
    const start = performance.now();

    const animate = (timestamp: number) => {
      const progress = Math.min(1, (timestamp - start) / duration);
      setValue(Math.floor(target * progress));
      if (progress < 1) {
        rafId = requestAnimationFrame(animate);
      }
    };

    rafId = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(rafId);
  }, [target]);

  return (
    <article className={styles.statCard}>
      <p className={styles.statValue}>
        {value}
        {suffix}
      </p>
      <p className={styles.statLabel}>{label}</p>
    </article>
  );
}

function App() {
  const { state, inputValue, setInputValue, checkURL, reset, history, clearHistory, deleteHistoryItem } = usePhishingDetector();
  const [activeView, setActiveView] = useState<MainView>('check');

  const handleSubmit = () => {
    checkURL(inputValue);
  };

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', 'dark');
    window.localStorage.setItem('theme', 'dark');
  }, []);

  const formatHistoryTime = (checkedAt: string): string => {
    const date = new Date(checkedAt);
    return Number.isNaN(date.getTime())
      ? '-'
      : date.toLocaleString('id-ID', {
          day: '2-digit',
          month: 'short',
          hour: '2-digit',
          minute: '2-digit',
        });
  };

  return (
    <div className={styles.app}>
      <CursorTrail />
      <Navbar />
      <main className={styles.main}>
        <HeroSection />
        
        <section id="url-input-section" className={styles.inputSection}>
          <div className={styles.container}>
            <div className={styles.viewTabs} role="tablist" aria-label="Navigasi fitur utama">
              <button
                type="button"
                role="tab"
                className={activeView === 'check' ? `${styles.tabButton} ${styles.tabButtonActive}` : styles.tabButton}
                onClick={() => setActiveView('check')}
              >
                Cek URL
              </button>
              <button
                type="button"
                role="tab"
                className={activeView === 'history' ? `${styles.tabButton} ${styles.tabButtonActive}` : styles.tabButton}
                onClick={() => setActiveView('history')}
              >
                Riwayat ({history.length})
              </button>
            </div>

            {activeView === 'check' && (
              <>
                <URLInput
                  inputValue={inputValue}
                  onInputChange={setInputValue}
                  onSubmit={handleSubmit}
                  state={state}
                />
                
                {state.status === 'loading' && <LoadingIndicator />}
                
                {state.status === 'success' && (
                  <ResultDisplay
                    url={state.url}
                    result={state.result}
                    onReset={reset}
                  />
                )}
                
                {state.status === 'error' && !state.message.includes('Format URL') && !state.message.includes('Masukkan URL') && (
                  <ErrorDisplay
                    message={state.message}
                    onRetry={reset}
                  />
                )}
              </>
            )}

            {activeView === 'history' && (
              <section className={styles.historySection} aria-label="Riwayat pengecekan URL">
                <div className={styles.historyHeader}>
                  <h2 className={styles.historyTitle}>Riwayat Pengecekan</h2>
                  <div className={styles.historyHeaderActions}>
                    <button
                      type="button"
                      className={styles.downloadCSVButton}
                      onClick={() => exportHistoryToCSV(history)}
                      disabled={history.length === 0}
                      title="Unduh riwayat sebagai file CSV"
                    >
                      ⬇ Unduh CSV
                    </button>
                    <button
                      type="button"
                      className={styles.clearHistoryButton}
                      onClick={clearHistory}
                      disabled={history.length === 0}
                    >
                      Hapus semua
                    </button>
                  </div>
                </div>
                {history.length === 0 ? (
                  <div className={styles.emptyHistory}>
                    <div className={styles.emptyIllustration} aria-hidden="true">📭</div>
                    <p>Belum ada riwayat pengecekan</p>
                    <p className={styles.emptySubtext}>URL yang Anda cek akan muncul di sini</p>
                  </div>
                ) : (
                  <>
                    <p className={styles.historyCount}>
                      {history.length} dari {50} data tersimpan
                    </p>
                    <ul className={styles.historyList}>
                      {history.map((item) => (
                        <li key={`${item.url}-${item.checkedAt}`} className={styles.historyItem}>
                          <div className={styles.historyItemMeta}>
                            <p className={styles.historyUrl} title={item.url}>{item.url}</p>
                            <span className={styles.historyTime}>{formatHistoryTime(item.checkedAt)}</span>
                          </div>
                          <div className={styles.historyActions}>
                            <span
                              className={
                                item.result.status === 'AMAN'
                                  ? styles.resultLegitimate
                                  : item.result.status === 'MENCURIGAKAN'
                                    ? styles.resultSuspicious
                                    : styles.resultPhishing
                              }
                            >
                              {item.result.status}
                            </span>
                            <button
                              type="button"
                              className={styles.useAgainButton}
                              onClick={() => {
                                setInputValue(item.url);
                                setActiveView('check');
                                void checkURL(item.url);
                              }}
                            >
                              Gunakan lagi
                            </button>
                            <button
                              type="button"
                              className={styles.deleteItemButton}
                              onClick={() => deleteHistoryItem(item.url, item.checkedAt)}
                              aria-label={`Hapus riwayat ${item.url}`}
                              title="Hapus entri ini"
                            >
                              ✕
                            </button>
                          </div>
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </section>
            )}
          </div>
        </section>
        <section id="cara-kerja" className={styles.howItWorks}>
          <div className={styles.container}>
            <h2 className={styles.sectionTitle}>Cara Kerja</h2>
            <div className={styles.steps}>
              <div className={styles.stepCard}>
                <span className={styles.stepNumber}>1</span>
                <span className={styles.stepIcon}>🔗</span>
                <h3>Masukkan URL</h3>
              </div>
              <span className={styles.stepArrow} aria-hidden="true">→</span>
              <div className={styles.stepCard}>
                <span className={styles.stepNumber}>2</span>
                <span className={`${styles.stepIcon} ${styles.stepIconCyan}`}>⚙</span>
                <h3>Sistem Menganalisis</h3>
              </div>
              <span className={styles.stepArrow} aria-hidden="true">→</span>
              <div className={styles.stepCard}>
                <span className={styles.stepNumber}>3</span>
                <span className={styles.stepIcon}>✅</span>
                <h3>Dapatkan Hasil</h3>
              </div>
            </div>
          </div>
        </section>

        <section className={styles.statistics}>
          <div className={styles.container}>
            <header className={styles.statisticsHeader}>
              <h2 className={styles.sectionTitle}>Dipercaya Ribuan Pengguna</h2>
              <p className={styles.statisticsSubtitle}>Angka yang membuktikan keandalan sistem kami</p>
            </header>
            <AnimatedStat target={500} suffix="K+" label="URL Dianalisis" />
            <AnimatedStat target={97} suffix="%" label="Tingkat Akurasi" />
            <AnimatedStat target={2} suffix=" Detik" label="Waktu Analisis" />
          </div>
        </section>

        <FeatureSection />

        <footer id="tentang" className={styles.footer}>
          <div className={styles.container}>
            <div className={styles.footerBrand}>
              <p className={styles.footerLogo}>🛡️ Phishing Detector</p>
              <p className={styles.footerDescription}>
                Platform pendeteksi phishing berbasis machine learning untuk membantu Anda mengecek keamanan URL dengan cepat.
              </p>
            </div>
            <div className={styles.footerLinks}>
              <a href="#beranda">Kebijakan Privasi</a>
              <a href="#beranda">Syarat Penggunaan</a>
            </div>
            <p className={styles.footerCopyright}>© {new Date().getFullYear()} Phishing Detector. Semua hak dilindungi.</p>
            <p className={styles.footerCopyright}> By Kelompok WebPhising XII SIJA B for Project SaaS dengan anggota kelompok :</p>
            <p className={styles.footerCopyright}> - Anggie Dwi Andini 08</p>
            <p className={styles.footerCopyright}> - Dzulfikar Ibnu Ilham pangestu 12</p>
            <p className={styles.footerCopyright}> - Erlangga Dheiga Pratama 14</p>
            <p className={styles.footerCopyright}> - Hafids Damas Arya Sutha Ramadhan 19</p>
            <p className={styles.footerCopyright}> - Jashon Chandra 23</p>
          </div>
        </footer>
      </main>
    </div>
  );
}

export default App;