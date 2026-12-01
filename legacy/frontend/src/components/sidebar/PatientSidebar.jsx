import { useMemo, useState } from 'react';
import PatientListItem from './PatientListItem.jsx';
import styles from './PatientSidebar.module.css';

export default function PatientSidebar({ patients, selectedPatientId, onSelectPatient }) {
  const [query, setQuery] = useState('');

  const filteredPatients = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) return patients;

    return patients.filter((patient) => {
      return (
        patient.first_name?.toLowerCase().includes(normalized) ||
        patient.last_name?.toLowerCase().includes(normalized) ||
        patient.name?.toLowerCase().includes(normalized) ||
        patient.patient_identifier?.toLowerCase().includes(normalized)
      );
    });
  }, [patients, query]);

  return (
    <aside className={styles.sidebar} aria-labelledby="patients-heading">
      <div className={styles.header}>
        <h2 id="patients-heading" className={`${styles.title} card-title-24pt`}>
          Patients
        </h2>
      </div>

      <label className={styles.searchField}>
        <svg
          className={styles.searchIcon}
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          aria-hidden="true"
        >
          <circle cx="8" cy="8" r="6.25" stroke="currentColor" strokeWidth="1.5" />
          <line
            x1="12.5"
            y1="12.5"
            x2="16.5"
            y2="16.5"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
          />
        </svg>
        <input
          type="search"
          className={styles.searchInput}
          placeholder="Search patients…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Search patients by name or patient ID"
        />
      </label>

      {filteredPatients.length === 0 ? (
        <p className={`${styles.noResults} body-secondary-info-14pt`}>
          No patients found for "{query}".
        </p>
      ) : (
        <ul className={styles.list}>
          {filteredPatients.map((patient) => (
            <PatientListItem
              key={patient.id}
              patient={patient}
              isSelected={patient.id === selectedPatientId}
              onSelect={() => onSelectPatient(patient.id)}
            />
          ))}
        </ul>
      )}
    </aside>
  );
}
