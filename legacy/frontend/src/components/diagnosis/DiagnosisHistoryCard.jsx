import BloodPressureChart from './BloodPressureChart.jsx';
import VitalStatCard from './VitalStatCard.jsx';
import { getLatestDiagnosisEntry } from '../../utils/vitals.js';
import { getLevelArrow } from '../../utils/vitalLevels.js';
import styles from './DiagnosisHistoryCard.module.css';

function LungsIcon() {
  return (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M12 3v7M8 10c-2.5 0-4 2-4 5s1 5 2.5 5 2-1.5 2-3.5v-6.5ZM16 10c2.5 0 4 2 4 5s-1 5-2.5 5-2-1.5-2-3.5v-6.5Z"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function ThermometerIcon() {
  return (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M12 14V5a2 2 0 1 0-4 0v9a4 4 0 1 0 4 0Z"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function HeartIcon() {
  return (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M12 20s-7-4.4-9.5-9A5.4 5.4 0 0 1 12 6.5 5.4 5.4 0 0 1 21.5 11c-2.5 4.6-9.5 9-9.5 9Z"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinejoin="round"
      />
      <path d="M5 12h3l1.5-3L11 15l1.5-4.5L14 12h4" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round" />
    </svg>
  );
}

export default function DiagnosisHistoryCard({ diagnosisHistory = [] }) {
  const latest = getLatestDiagnosisEntry(diagnosisHistory);

  return (
    <section className={styles.card} aria-labelledby="diagnosis-history-heading">
      <h2 id="diagnosis-history-heading" className={`${styles.title} card-title-24pt`}>
        Diagnosis History
      </h2>

      <div className={styles.bpPanel}>
        <div className={styles.bpHeader}>
          <h3 className={`${styles.bpTitle} inner-card-title-18pt`}>Blood Pressure</h3>
          {latest && (
            <span className={styles.rangeLabel}>
              Last 6 months
              <svg width="10" height="6" viewBox="0 0 10 6" fill="none" aria-hidden="true">
                <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
              </svg>
            </span>
          )}
        </div>

        {!latest ? (
          <p className={`${styles.emptyState} body-secondary-info-14pt`}>
            No vital signs have been recorded for this patient yet.
          </p>
        ) : (
        <div className={styles.bpBody}>
          <div className={styles.chartWrapper}>
            <BloodPressureChart diagnosisHistory={diagnosisHistory} />
          </div>

          <div className={styles.legend}>
            {latest && (
              <>
                <div className={styles.legendItem}>
                  <span className={`${styles.legendDot} ${styles.legendDotSystolic}`} aria-hidden="true" />
                  <span className={styles.legendLabel}>Systolic</span>
                  <span className={styles.legendValue}>{latest.blood_pressure.systolic.value}</span>
                  <span className={styles.legendLevel}>
                    {getLevelArrow(latest.blood_pressure.systolic.levels) && (
                      <span aria-hidden="true">{getLevelArrow(latest.blood_pressure.systolic.levels)} </span>
                    )}
                    {latest.blood_pressure.systolic.levels}
                  </span>
                </div>

                <div className={styles.legendItem}>
                  <span className={`${styles.legendDot} ${styles.legendDotDiastolic}`} aria-hidden="true" />
                  <span className={styles.legendLabel}>Diastolic</span>
                  <span className={styles.legendValue}>{latest.blood_pressure.diastolic.value}</span>
                  <span className={styles.legendLevel}>
                    {getLevelArrow(latest.blood_pressure.diastolic.levels) && (
                      <span aria-hidden="true">{getLevelArrow(latest.blood_pressure.diastolic.levels)} </span>
                    )}
                    {latest.blood_pressure.diastolic.levels}
                  </span>
                </div>
              </>
            )}
          </div>
        </div>
        )}
      </div>

      {latest && (
        <div className={styles.vitalsGrid}>
          <VitalStatCard
            icon={<LungsIcon />}
            label="Respiratory Rate"
            value={latest.respiratory_rate.value}
            unit="bpm"
            level={latest.respiratory_rate.levels}
            colorVariant="respiratory"
          />
          <VitalStatCard
            icon={<ThermometerIcon />}
            label="Temperature"
            value={latest.temperature.value}
            unit="°F"
            level={latest.temperature.levels}
            colorVariant="temperature"
          />
          <VitalStatCard
            icon={<HeartIcon />}
            label="Heart Rate"
            value={latest.heart_rate.value}
            unit="bpm"
            level={latest.heart_rate.levels}
            colorVariant="heartrate"
          />
        </div>
      )}
    </section>
  );
}
