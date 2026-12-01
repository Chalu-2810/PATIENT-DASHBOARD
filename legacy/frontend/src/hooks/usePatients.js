import { useEffect, useState } from 'react';
import { fetchPatientList, fetchPatientDashboardData } from '../services/patientService.js';

/**
 * Two independent async lifecycles:
 *  1. The patient list (sidebar) - fetched once on mount.
 *  2. The selected patient's full dashboard data - re-fetched every time
 *     selectedPatientId changes (real patient switching, not the old
 *     hardcoded-to-one-name behavior).
 * Each has its own isMounted guard so a fast patient switch can't let a
 * stale response overwrite a newer one, and so unmounting mid-request
 * never sets state on a gone component.
 */
export function usePatients() {
  const [patients, setPatients] = useState([]);
  const [listLoading, setListLoading] = useState(true);
  const [listError, setListError] = useState(null);

  const [selectedPatientId, setSelectedPatientId] = useState(null);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState(null);

  useEffect(() => {
    let isMounted = true;

    async function loadList() {
      try {
        setListLoading(true);
        setListError(null);
        const data = await fetchPatientList();
        if (!isMounted) return;
        setPatients(data);
        // Default to the first patient so the dashboard isn't empty on load.
        if (data.length > 0) {
          setSelectedPatientId(data[0].id);
        }
      } catch (err) {
        if (isMounted) setListError(err.message || 'Failed to load patients.');
      } finally {
        if (isMounted) setListLoading(false);
      }
    }

    loadList();
    return () => {
      isMounted = false;
    };
  }, []);

  useEffect(() => {
    if (selectedPatientId == null) return undefined;

    let isMounted = true;

    async function loadDetail() {
      try {
        setDetailLoading(true);
        setDetailError(null);
        const data = await fetchPatientDashboardData(selectedPatientId);
        if (isMounted) setSelectedPatient(data);
      } catch (err) {
        if (isMounted) setDetailError(err.message || 'Failed to load patient details.');
      } finally {
        if (isMounted) setDetailLoading(false);
      }
    }

    loadDetail();
    return () => {
      isMounted = false;
    };
  }, [selectedPatientId]);

  return {
    patients,
    selectedPatientId,
    selectedPatient,
    selectPatient: setSelectedPatientId,
    // Deliberately NOT `detailLoading && !selectedPatient` - that would
    // keep rendering the previously-selected patient's data (stale) while
    // a newly-selected patient's detail fetch is still in flight, which
    // looks like Patient A's data remaining visible under Patient B's
    // highlighted sidebar row. Any in-flight detail fetch shows the
    // loading state instead, whether it's the first load or a switch.
    loading: listLoading || detailLoading,
    error: listError || detailError,
  };
}
