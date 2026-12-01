import { apiRequest } from './apiClient.js';
import { adaptPatientForDashboard, adaptPatientSummary } from './patientAdapter.js';

/**
 * Fetches the patient list (lightweight summaries) for the sidebar.
 * Previously this was the only call the app made, and the component
 * filtered a hardcoded name out of it; it's now a real paginated list
 * from our own backend, and every patient in it is selectable.
 */
export async function fetchPatientList() {
  const summaries = await apiRequest('/patients', { method: 'GET' });
  return summaries.map(adaptPatientSummary);
}

/**
 * Fetches everything needed to render the full dashboard for one
 * patient - detail, vitals, medical records, and labs are four separate
 * REST resources on our backend (see app/api/v1/patients.py), fetched in
 * parallel and merged into the single shape the dashboard components
 * expect via adaptPatientForDashboard.
 */
export async function fetchPatientDashboardData(patientId) {
  // The core patient record is fetched on its own first and allowed to
  // throw - without it there's nothing to render at all, so that failure
  // should surface as a real error (handled by the caller/hook).
  const detail = await apiRequest(`/patients/${patientId}`, { method: 'GET' });

  // Vitals/records/labs are independent sections of the dashboard. A
  // transient failure on just one (e.g. the labs endpoint briefly down)
  // shouldn't blank out sections that loaded fine - each missing section
  // degrades to empty (the existing empty-state UI), not a hard error,
  // and the failure is logged so it's not silently swallowed.
  const results = await Promise.allSettled([
    apiRequest(`/patients/${patientId}/vitals`, { method: 'GET' }),
    apiRequest(`/patients/${patientId}/medical-records`, { method: 'GET' }),
    apiRequest(`/patients/${patientId}/labs`, { method: 'GET' }),
  ]);

  const [vitalsResult, medicalRecordsResult, labResultsResult] = results;
  const sectionNames = ['vitals', 'medical records', 'labs'];

  results.forEach((result, i) => {
    if (result.status === 'rejected') {
      // eslint-disable-next-line no-console
      console.error(`Failed to load ${sectionNames[i]} for patient ${patientId}:`, result.reason);
    }
  });

  return adaptPatientForDashboard({
    detail,
    vitals: vitalsResult.status === 'fulfilled' ? vitalsResult.value : [],
    medicalRecords: medicalRecordsResult.status === 'fulfilled' ? medicalRecordsResult.value : [],
    labResults: labResultsResult.status === 'fulfilled' ? labResultsResult.value : [],
  });
}
