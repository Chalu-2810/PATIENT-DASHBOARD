import { usePatients } from '../hooks/usePatients.js';
import TopNav from '../components/layout/TopNav.jsx';
import PatientSidebar from '../components/sidebar/PatientSidebar.jsx';
import DiagnosisHistoryCard from '../components/diagnosis/DiagnosisHistoryCard.jsx';
import DiagnosticListTable from '../components/diagnostics/DiagnosticListTable.jsx';
import PatientProfileCard from '../components/profile/PatientProfileCard.jsx';
import LabResultsCard from '../components/labresults/LabResultsCard.jsx';
import LoadingSpinner from '../components/common/LoadingSpinner.jsx';
import ErrorMessage from '../components/common/ErrorMessage.jsx';

export default function DashboardPage({ onLogout }) {
  const { patients, selectedPatientId, selectedPatient, selectPatient, loading, error } = usePatients();

  return (
    <div className="dashboard-shell">
      {/* Visually hidden but first in reading order, so screen reader
          users land on a meaningful page title before encountering the
          nav or the first visible h2 ("Patients"). Card titles below are
          all h2/h3 siblings under this single h1. */}
      <h1 className="visually-hidden">
        {selectedPatient ? `${selectedPatient.name} — Patient Dashboard` : 'Patient Dashboard'}
      </h1>

      <TopNav
        practitionerName="Dr. Jose Simmons"
        practitionerRole="General Practitioner"
        onLogout={onLogout}
      />

      <main className={selectedPatient ? 'dashboard-main' : 'dashboard-main-status'}>
        {loading && <LoadingSpinner />}

        {!loading && error && <ErrorMessage message={error} />}

        {!loading && !error && selectedPatient && (
          <>
            <div className="dashboard-main__sidebar">
              <PatientSidebar
                patients={patients}
                selectedPatientId={selectedPatientId}
                onSelectPatient={selectPatient}
              />
            </div>

            <div className="dashboard-main__content">
              <DiagnosisHistoryCard diagnosisHistory={selectedPatient.diagnosis_history} />
              <DiagnosticListTable diagnosticList={selectedPatient.diagnostic_list} />
            </div>

            <div className="dashboard-main__aside">
              <PatientProfileCard patient={selectedPatient} />
              <LabResultsCard labResults={selectedPatient.lab_results} />
            </div>
          </>
        )}
      </main>
    </div>
  );
}
