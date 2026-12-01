const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

const TOKEN_STORAGE_KEY = 'patient_dashboard_token';

// Token storage: localStorage, for simplicity at this phase. Known
// trade-off, not silently glossed over: localStorage is readable by any
// JS on the page, so it's vulnerable to XSS token theft in a way an
// httpOnly cookie wouldn't be. Acceptable for this phase (synthetic data,
// portfolio-stage product), but a real production deployment handling
// real patient data should move to httpOnly cookie-based sessions instead.
export function getToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
}

// Listeners notified when a request comes back 401, so the app can react
// (e.g. drop back to the login screen) without every call site needing
// to know about that concern individually.
const unauthorizedListeners = new Set();

export function onUnauthorized(listener) {
  unauthorizedListeners.add(listener);
  return () => unauthorizedListeners.delete(listener);
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/**
 * FastAPI's `detail` field is a plain string for most errors (401, 403,
 * 404, 409, 500) but an ARRAY of {loc, msg, type} objects for 422
 * validation errors. Passing the array straight to `Error(message)`
 * would stringify as "[object Object],[object Object]" in the UI -
 * this formats it into one readable sentence instead.
 */
function formatErrorDetail(detail, fallback) {
  if (!detail) return fallback;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((e) => {
        const field = Array.isArray(e.loc) ? e.loc[e.loc.length - 1] : 'field';
        return `${field}: ${e.msg}`;
      })
      .join('; ');
  }
  return fallback;
}

/**
 * @param {string} path - e.g. '/patients' (appended to VITE_API_BASE_URL)
 * @param {RequestInit} options
 * @param {{ auth?: boolean }} config - auth defaults to true (attach JWT)
 */
export async function apiRequest(path, options = {}, { auth = true } = {}) {
  if (!API_BASE_URL) {
    throw new ApiError(
      'VITE_API_BASE_URL is not set. Copy .env.example to .env and fill in the values.',
      0
    );
  }

  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };

  if (auth) {
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 10000);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers,
      signal: controller.signal,
    });
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new ApiError('The request timed out. Please try again.', 0);
    }
    throw new ApiError('Could not reach the server. Is the backend running?', 0);
  } finally {
    clearTimeout(timeoutId);
  }

  if (response.status === 401) {
    unauthorizedListeners.forEach((listener) => listener());
    const body = await response.json().catch(() => ({}));
    throw new ApiError(
      formatErrorDetail(body.detail, 'Your session has expired. Please log in again.'),
      401
    );
  }

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(
      formatErrorDetail(body.detail, `Request failed with status ${response.status}`),
      response.status
    );
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}
