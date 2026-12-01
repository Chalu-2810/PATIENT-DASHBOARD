from datetime import date


def calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def format_date(d: date | None, fmt: str = "%B %d, %Y") -> str:
    if d is None:
        return "—"
    return d.strftime(fmt)


def full_name(first_name: str, last_name: str) -> str:
    return f"{first_name} {last_name}"
