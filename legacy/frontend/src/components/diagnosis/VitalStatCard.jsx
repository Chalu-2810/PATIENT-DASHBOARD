import styles from './DiagnosisHistoryCard.module.css';
import { getLevelArrow } from '../../utils/vitalLevels.js';

export default function VitalStatCard({ icon, label, value, unit, level, colorVariant }) {
  const arrow = getLevelArrow(level);

  return (
    <div className={`${styles.vitalCard} ${styles[`vitalCard--${colorVariant}`]}`}>
      <span className={styles.vitalIcon}>{icon}</span>
      <p className={`${styles.vitalLabel} body-secondary-info-14pt`}>{label}</p>
      <p className={styles.vitalValue}>
        {value} <span className={styles.vitalUnit}>{unit}</span>
      </p>
      <p className={styles.vitalLevel}>
        {arrow && <span aria-hidden="true">{arrow} </span>}
        {level}
      </p>
    </div>
  );
}
