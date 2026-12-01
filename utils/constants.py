ROLES = ["ADMIN", "DOCTOR", "PATIENT"]
WRITE_ROLES = ("ADMIN",)  # Section 9: only ADMIN can create/edit/archive patients
READ_ROLES = ("ADMIN", "DOCTOR")  # DOCTOR can view all patients; PATIENT is restricted to self

GENDERS = ["Female", "Male", "Other", "Prefer not to say"]

STATUS_COLORS = {
    "Normal": "#0BD984",
    "Lower than Average": "#055A92",
    "Higher than Average": "#FF6200",
    "High": "#FF6200",
    "Low": "#055A92",
    "Critical": "#D32F2F",
    "Unknown": "#878787",
}

PRIMARY_COLOR = "#007BC7"
ACCENT_COLOR = "#01F0D0"
