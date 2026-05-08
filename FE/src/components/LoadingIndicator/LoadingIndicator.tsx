import styles from './LoadingIndicator.module.css';

export default function LoadingIndicator() {
  return (
    <div className={styles.container} aria-live="polite" aria-busy="true">
      <div className={styles.skeletonCard}>
        <div className={styles.spinner} aria-hidden="true"></div>
        <div className={styles.skeletonTitle}></div>
        <div className={styles.skeletonUrlLabel}></div>
        <div className={styles.skeletonUrlValue}></div>
        <div className={styles.skeletonButton}></div>
      </div>
      <p className={styles.text}>Memeriksa URL...</p>
      <p className={styles.subtext}>Sedang menganalisis keamanan tautan Anda</p>
    </div>
  );
}
