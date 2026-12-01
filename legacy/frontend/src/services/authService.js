import { apiRequest, setToken, clearToken, getToken } from './apiClient.js';

export async function login(email, password) {
  const data = await apiRequest(
    '/auth/login',
    { method: 'POST', body: JSON.stringify({ email, password }) },
    { auth: false }
  );
  setToken(data.access_token);
  return data.user;
}

export function logout() {
  clearToken();
}

export function isAuthenticated() {
  return Boolean(getToken());
}

export async function fetchCurrentUser() {
  return apiRequest('/auth/me', { method: 'GET' });
}
