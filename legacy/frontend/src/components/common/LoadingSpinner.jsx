import styles from './LoadingSpinner.module.css';

export default function LoadingSpinner({ label = 'Loading patient data…' }) {
  return (
    <div className={styles.wrapper} role="status" aria-live="polite">
      <div className={styles.spinner} aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}
