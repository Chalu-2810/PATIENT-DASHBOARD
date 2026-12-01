/**
 * Converts an ISO date string ("1996-08-23") to the mockup's display
 * format ("August 23, 1996"). Parsed manually (not via `new Date(str)`
 * directly on the string) to avoid UTC/local timezone off-by-one-day
 * bugs that are common with date-only ISO strings.
 */
export function formatDateOfBirth(isoDateString) {
  if (!isoDateString) return '—';

  const [year, month, day] = isoDateString.split('-').map(Number);
  const date = new Date(year, month - 1, day);

  return date.toLocaleDateString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  });
}
