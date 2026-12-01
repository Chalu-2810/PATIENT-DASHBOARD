import LabResultItem from './LabResultItem.jsx';
import styles from './LabResultsCard.module.css';

export default function LabResultsCard({ labResults = [] }) {
  return (
    <section className={styles.card} aria-labelledby="lab-results-heading">
      <h2 id="lab-results-heading" className={`${styles.title} card-title-24pt`}>
        Lab Results
      </h2>

      {labResults.length === 0 ? (
        <p className={`${styles.empty} body-secondary-info-14pt`}>No lab results available.</p>
      ) : (
        <ul className={styles.list}>
          {labResults.map((resultName, index) => (
            // The API returns lab_results as a plain array of strings with
            // no id field, so index is used as the key. Acceptable here
            // since this is a static, non-reorderable list.
            <LabResultItem key={`${resultName}-${index}`} name={resultName} />
          ))}
        </ul>
      )}
    </section>
  );
}
