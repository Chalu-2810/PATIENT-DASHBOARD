"""
Converts a raw vital-sign value into a "Higher than Average" /
"Lower than Average" / "Normal" label for display, mirroring what the
original test API returned pre-computed.

IMPORTANT: these thresholds are simplified, illustrative reference ranges
for a synthetic-data demo UI, not a clinically validated decision-support
tool. This is not medical advice and must not be presented as such or
used for real clinical decisions. A real product would need these
reviewed and signed off by a clinician before going anywhere near real
patient care.
"""


def _level(value, low, high):
    if value is None:
        return None
    if value < low:
        return "Lower than Average"
    if value > high:
        return "Higher than Average"
    return "Normal"


def systolic_level(value):
    return _level(value, 90, 120)


def diastolic_level(value):
    return _level(value, 60, 80)


def heart_rate_level(value):
    return _level(value, 60, 100)


def respiratory_rate_level(value):
    return _level(value, 12, 20)


def temperature_level(value):
    return _level(value, 97.0, 99.0)


def oxygen_saturation_level(value):
    if value is None:
        return None
    return "Lower than Average" if value < 95 else "Normal"
