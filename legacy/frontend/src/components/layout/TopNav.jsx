import styles from './TopNav.module.css';

const NAV_ITEMS = [
  { label: 'Overview', icon: 'home' },
  { label: 'Patients', icon: 'patients' },
  { label: 'Schedule', icon: 'schedule' },
  { label: 'Message', icon: 'message' },
  { label: 'Transactions', icon: 'transactions' },
];

const ACTIVE_LABEL = 'Patients';

function NavIcon({ type }) {
  switch (type) {
    case 'home':
      return (
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <path
            d="M2.5 7.5 9 2l6.5 5.5V15a1 1 0 0 1-1 1H3.5a1 1 0 0 1-1-1V7.5Z"
            stroke="currentColor"
            strokeWidth="1.4"
            strokeLinejoin="round"
          />
        </svg>
      );
    case 'patients':
      return (
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <circle cx="6.5" cy="6" r="2.2" stroke="currentColor" strokeWidth="1.4" />
          <circle cx="12.5" cy="7" r="1.8" stroke="currentColor" strokeWidth="1.4" />
          <path
            d="M2.5 15c0-2.2 1.8-4 4-4s4 1.8 4 4M10.5 15c0-1.8 1.4-3.2 3.2-3.2 1.4 0 2.3.7 2.8 1.7"
            stroke="currentColor"
            strokeWidth="1.4"
            strokeLinecap="round"
          />
        </svg>
      );
    case 'schedule':
      return (
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <rect x="2.5" y="3.5" width="13" height="12" rx="1.5" stroke="currentColor" strokeWidth="1.4" />
          <path d="M2.5 7h13M6 2v3M12 2v3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      );
    case 'message':
      return (
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <path
            d="M2.5 4.5h13v8h-8L4 15v-2.5H2.5v-8Z"
            stroke="currentColor"
            strokeWidth="1.4"
            strokeLinejoin="round"
          />
        </svg>
      );
    case 'transactions':
      return (
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <rect x="2.5" y="4.5" width="13" height="9" rx="1.5" stroke="currentColor" strokeWidth="1.4" />
          <path d="M2.5 7.5h13" stroke="currentColor" strokeWidth="1.4" />
        </svg>
      );
    default:
      return null;
  }
}

function getInitials(name = '') {
  return name
    .split(' ')
    .filter(Boolean)
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();
}

export default function TopNav({ practitionerName, practitionerRole, practitionerPhoto, onLogout }) {
  return (
    <header className={styles.header}>
      <div className={styles.logo}>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path
            d="M12 2c3 3 6 5.5 6 10a6 6 0 1 1-12 0c0-4.5 3-7 6-10Z"
            fill="var(--color-mint-accent)"
          />
        </svg>
        <span className={styles.logoText}>
          Tech<span className={styles.logoAccent}>.Care</span>
        </span>
      </div>

      <nav aria-label="Primary" className={styles.nav}>
        <ul className={styles.navList}>
          {NAV_ITEMS.map(({ label, icon }) => {
            const isActive = label === ACTIVE_LABEL;
            return (
              <li key={label}>
                <span
                  className={`${styles.navItem} ${isActive ? styles.navItemActive : ''}`}
                  aria-current={isActive ? 'page' : undefined}
                  title={label}
                >
                  <NavIcon type={icon} />
                  <span>{label}</span>
                </span>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className={styles.profile}>
        {practitionerPhoto ? (
          <img
            className={styles.profileAvatar}
            src={practitionerPhoto}
            alt={`${practitionerName}'s profile photo`}
            width={40}
            height={40}
          />
        ) : (
          <span className={styles.profileAvatarFallback} aria-hidden="true">
            {getInitials(practitionerName)}
          </span>
        )}
        <div className={styles.profileDetails}>
          <span className={`${styles.profileName} body-emphasized-14pt`}>{practitionerName}</span>
          <span className={`${styles.profileRole} body-secondary-info-14pt`}>{practitionerRole}</span>
        </div>

        <button type="button" className={styles.iconButton} aria-label="Settings" disabled>
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
            <circle cx="9" cy="9" r="2.4" stroke="currentColor" strokeWidth="1.4" />
            <path
              d="M9 2.5v1.6M9 13.9v1.6M15.5 9h-1.6M4.1 9H2.5M13.4 4.6l-1.1 1.1M5.7 12.3l-1.1 1.1M13.4 13.4l-1.1-1.1M5.7 5.7 4.6 4.6"
              stroke="currentColor"
              strokeWidth="1.4"
              strokeLinecap="round"
            />
          </svg>
        </button>

        <button type="button" className={styles.iconButton} aria-label="Log out" onClick={onLogout}>
          <svg width="4" height="16" viewBox="0 0 4 16" fill="none" aria-hidden="true">
            <circle cx="2" cy="2" r="2" fill="currentColor" />
            <circle cx="2" cy="8" r="2" fill="currentColor" />
            <circle cx="2" cy="14" r="2" fill="currentColor" />
          </svg>
        </button>
      </div>
    </header>
  );
}
