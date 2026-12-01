import { formatDateOfBirth } from '../../utils/dateFormat.js';
import styles from './PatientProfileCard.module.css';

function CalendarIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <rect x="2.5" y="3.5" width="13" height="12" rx="1.5" stroke="currentColor" strokeWidth="1.4" />
      <path d="M2.5 7h13M6 2v3M12 2v3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  );
}

function GenderIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <circle cx="9" cy="6.5" r="3.5" stroke="currentColor" strokeWidth="1.4" />
      <path d="M9 10v5.5M6.5 13h5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  );
}

function PhoneIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <path
        d="M4 2.5c-1 0-1.5.5-1.5 1.5 0 6 5.5 11.5 11.5 11.5 1 0 1.5-.5 1.5-1.5v-1.8l-3-1-1 1.3a9 9 0 0 1-4-4l1.3-1-1-3H4Z"
        stroke="currentColor"
        strokeWidth="1.3"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function ShieldIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      <path
        d="M9 2 15 4.5v4c0 4-2.5 6.5-6 7.5-3.5-1-6-3.5-6-7.5v-4L9 2Z"
        stroke="currentColor"
        strokeWidth="1.4"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export default function PatientProfileCard({ patient }) {
  const {
    name,
    profile_picture: profilePicture,
    date_of_birth: dateOfBirth,
    gender,
    phone_number: phoneNumber,
    emergency_contact: emergencyContact,
    insurance_type: insuranceType,
  } = patient;

  const infoRows = [
    { icon: <CalendarIcon />, label: 'Date Of Birth', value: formatDateOfBirth(dateOfBirth) },
    { icon: <GenderIcon />, label: 'Gender', value: gender },
    { icon: <PhoneIcon />, label: 'Contact Info.', value: phoneNumber },
    { icon: <PhoneIcon />, label: 'Emergency Contacts', value: emergencyContact },
    { icon: <ShieldIcon />, label: 'Insurance Provider', value: insuranceType },
  ];

  return (
    <section className={styles.card} aria-labelledby="patient-profile-heading">
      <img
        className={styles.photo}
        src={profilePicture}
        alt={`${name}'s profile photo`}
        width={120}
        height={120}
      />

      <h2 id="patient-profile-heading" className={`${styles.name} inner-card-title-18pt`}>
        {name}
      </h2>

      <dl className={styles.infoList}>
        {infoRows.map(({ icon, label, value }) => (
          <div className={styles.infoRow} key={label}>
            <span className={styles.infoIcon}>{icon}</span>
            <div className={styles.infoText}>
              <dt className={`${styles.infoLabel} body-secondary-info-14pt`}>{label}</dt>
              <dd className={`${styles.infoValue} body-emphasized-14pt`}>{value}</dd>
            </div>
          </div>
        ))}
      </dl>

      <button type="button" className={styles.showAllButton} disabled>
        Show All Information
      </button>
    </section>
  );
}
