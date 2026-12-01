import styles from './PatientSidebar.module.css';

export default function PatientListItem({ patient, isSelected, onSelect }) {
  const { name, gender, age, profile_picture: profilePicture } = patient;

  return (
    <li
      className={`${styles.listItem} ${isSelected ? styles.listItemSelected : ''}`}
      aria-current={isSelected ? 'true' : undefined}
    >
      <button type="button" className={styles.selectButton} onClick={onSelect}>
        <img
          className={styles.avatar}
          src={profilePicture}
          alt={`${name}'s profile photo`}
          width={40}
          height={40}
        />

        <span className={styles.details}>
          <span className={`${styles.name} body-emphasized-14pt`}>{name}</span>
          <span className={`${styles.meta} body-secondary-info-14pt`}>
            {gender}, {age}
          </span>
        </span>
      </button>

      <button
        type="button"
        className={styles.moreButton}
        aria-label={`More options for ${name}`}
        disabled
      >
        <svg width="16" height="4" viewBox="0 0 16 4" fill="none" aria-hidden="true">
          <circle cx="2" cy="2" r="2" fill="currentColor" />
          <circle cx="8" cy="2" r="2" fill="currentColor" />
          <circle cx="14" cy="2" r="2" fill="currentColor" />
        </svg>
      </button>
    </li>
  );
}
