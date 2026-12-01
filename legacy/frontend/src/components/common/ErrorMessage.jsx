import styles from './ErrorMessage.module.css';

export default function ErrorMessage({ message }) {
  return (
    <div className={styles.wrapper} role="alert">
      <p className={styles.title}>Unable to load patient data</p>
      <p className={styles.detail}>{message}</p>
    </div>
  );
}
