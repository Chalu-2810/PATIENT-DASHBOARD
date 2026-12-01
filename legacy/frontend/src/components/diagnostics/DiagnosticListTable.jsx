import styles from './DiagnosticListTable.module.css';

export default function DiagnosticListTable({ diagnosticList = [] }) {
  return (
    <section className={styles.card} aria-labelledby="diagnostic-list-heading">
      <h2 id="diagnostic-list-heading" className={`${styles.title} card-title-24pt`}>
        Diagnostic List
      </h2>

      {diagnosticList.length === 0 ? (
        <p className={`${styles.empty} body-secondary-info-14pt`}>No diagnostic entries available.</p>
      ) : (
        <table className={styles.table}>
          <thead>
            <tr>
              <th scope="col" className="body-secondary-info-14pt">
                Problem/Diagnosis
              </th>
              <th scope="col" className="body-secondary-info-14pt">
                Description
              </th>
              <th scope="col" className="body-secondary-info-14pt">
                Status
              </th>
            </tr>
          </thead>
          <tbody>
            {diagnosticList.map((entry, index) => (
              <tr key={`${entry.name}-${index}`}>
                <th scope="row" className={`${styles.problemCell} body-emphasized-14pt`}>
                  {entry.name}
                </th>
                <td className="body-regular-14">{entry.description}</td>
                <td className="body-regular-14">{entry.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
