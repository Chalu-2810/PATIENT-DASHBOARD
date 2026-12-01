/**
 * The API returns diagnosis_history as an array ordered oldest → newest.
 * The chart needs the whole array; the vital-stat cards and the chart's
 * "current value" callouts need just the most recent entry. Centralized
 * here so that lookup logic isn't duplicated across components.
 */
export function getLatestDiagnosisEntry(diagnosisHistory = []) {
  if (!diagnosisHistory.length) return null;
  return diagnosisHistory[diagnosisHistory.length - 1];
}
