import styles from './LabResultsCard.module.css';

function DownloadIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <path
        d="M9 2.5v9M5.5 8l3.5 3.5L12.5 8M3 14h12"
        stroke="currentColor"
        strokeWidth="1.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export default function LabResultItem({ name }) {
  return (
    <li className={styles.item}>
      <span className={`${styles.name} body-regular-14`}>{name}</span>

      <button type="button" className={styles.downloadButton} aria-label={`Download ${name} results`} disabled>
        <DownloadIcon />
      </button>
    </li>
  );
}
