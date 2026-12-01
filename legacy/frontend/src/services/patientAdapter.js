/**
 * Maps our FastAPI backend's REST resources (patient detail + vitals +
 * medical records + labs, each its own endpoint) into the single-object
 * shape the existing dashboard components were built against (originally
 * the third-party test API's shape: diagnosis_history / diagnostic_list /
 * lab_results as a string array). Keeping this translation in one place
 * means PatientProfileCard, DiagnosisHistoryCard, DiagnosticListTable,
 * LabResultsCard, BloodPressureChart etc. required zero changes.
 */

const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

function vitalToDiagnosisEntry(vital) {
  const recordedAt = new Date(vital.recorded_at);
  return {
    month: MONTH_NAMES[recordedAt.getMonth()],
    year: recordedAt.getFullYear(),
    blood_pressure: {
      systolic: { value: vital.systolic_bp, levels: vital.systolic_level },
      diastolic: { value: vital.diastolic_bp, levels: vital.diastolic_level },
    },
    heart_rate: { value: vital.heart_rate, levels: vital.heart_rate_level },
    respiratory_rate: { value: vital.respiratory_rate, levels: vital.respiratory_rate_level },
    temperature: { value: vital.temperature, levels: vital.temperature_level },
  };
}

export function adaptPatientForDashboard({ detail, vitals, medicalRecords, labResults }) {
  return {
    id: detail.id,
    name: `${detail.first_name} ${detail.last_name}`,
    gender: detail.gender,
    age: detail.age,
    profile_picture: detail.profile_picture_url,
    date_of_birth: detail.date_of_birth,
    phone_number: detail.phone_number,
    emergency_contact: detail.emergency_contact_phone,
    insurance_type: detail.insurance_provider,

    // Vitals already come back ordered oldest -> newest (see
    // crud/patient.py get_vitals_for_patient), matching what
    // BloodPressureChart and getLatestDiagnosisEntry both assume.
    diagnosis_history: vitals.map(vitalToDiagnosisEntry),

    diagnostic_list: medicalRecords
      .filter((record) => record.record_type === 'diagnosis' && record.diagnosis)
      .map((record) => ({
        name: record.diagnosis.name,
        description: record.diagnosis.description,
        status: record.diagnosis.status,
      })),

    lab_results: labResults.map((lab) => lab.test_name),
  };
}

/** Sidebar only needs the lightweight summary shape - no need to adapt. */
export function adaptPatientSummary(summary) {
  return {
    id: summary.id,
    name: `${summary.first_name} ${summary.last_name}`,
    first_name: summary.first_name,
    last_name: summary.last_name,
    patient_identifier: summary.patient_identifier,
    gender: summary.gender,
    age: summary.age,
    profile_picture: summary.profile_picture_url,
  };
}
