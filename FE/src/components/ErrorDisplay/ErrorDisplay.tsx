import styles from './ErrorDisplay.module.css';

interface ErrorDisplayProps {
  message: string;
  onRetry?: () => void;
}

/**
 * ErrorDisplay component
 * Displays inline error messages for API failures, timeouts, and validation errors
 * Requirements: 3.4, 3.5
 */
export function ErrorDisplay({ message, onRetry }: ErrorDisplayProps) {
  return (
    <div className={styles.errorContainer} role="alert" aria-live="polite">
      <div className={styles.errorIcon}>
        <svg
          width="24"
          height="24"
          viewBox="0 0 24 24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          aria-hidden="true"
        >
          <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
          <path d="M12 8v4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          <circle cx="12" cy="16" r="1" fill="currentColor" />
        </svg>
      </div>
      <div className={styles.errorContent}>
        <p className={styles.errorMessage}>{message}</p>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className={styles.retryButton}
            aria-label="Coba lagi"
          >
            Coba Lagi
          </button>
        )}
      </div>
    </div>
  );
}
