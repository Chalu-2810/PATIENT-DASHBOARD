/**
 * Maps a vitals "levels" string from the API (e.g. blood_pressure.systolic.levels,
 * heart_rate.levels) to a directional arrow character for display.
 *
 * Previously this mapping was duplicated in both VitalStatCard.jsx and
 * DiagnosisHistoryCard.jsx — consolidated here as a final cleanup pass so
 * there's one place to update if the API ever introduces a new level string.
 */
export const LEVEL_ARROW = {
  'Higher than Average': '▲',
  'Lower than Average': '▼',
  Normal: null,
};

export function getLevelArrow(level) {
  return LEVEL_ARROW[level] ?? null;
}
