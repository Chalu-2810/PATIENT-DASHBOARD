import { useEffect, useState } from 'react';
import DashboardPage from './pages/DashboardPage.jsx';
import LoginPage from './components/auth/LoginPage.jsx';
import { isAuthenticated, logout } from './services/authService.js';
import { onUnauthorized } from './services/apiClient.js';

export default function App() {
  const [authed, setAuthed] = useState(isAuthenticated());

  // Any API call anywhere in the app that comes back 401 drops the user
  // back to the login screen, not just the initial auth check.
  useEffect(() => {
    return onUnauthorized(() => {
      logout();
      setAuthed(false);
    });
  }, []);

  function handleLogout() {
    logout();
    setAuthed(false);
  }

  if (!authed) {
    return <LoginPage onLoginSuccess={() => setAuthed(true)} />;
  }

  return <DashboardPage onLogout={handleLogout} />;
}
