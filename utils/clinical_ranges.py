"""
Reused directly from legacy/backend/app/core/clinical_ranges.py.

IMPORTANT: these thresholds are simplified, illustrative reference ranges
for a synthetic-data demo UI, not a clinically validated decision-support
tool. This is not medical advice and must not be presented as such or
used for real clinical decisions.
"""
from typing import Optional


def _level(value: Optional[float], low: float, high: float) -> Optional[str]:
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


def lab_status(value: Optional[float], reference_low: Optional[float], reference_high: Optional[float]) -> str:
    """Computes a lab result's status FROM the stored value and reference
    range, per the spec's explicit requirement that status not be a
    hardcoded label. 'Critical' is flagged when a value is more than 50%
    outside the reference band on either side - a simple, documented
    heuristic, not a clinical standard."""
    if value is None or reference_low is None or reference_high is None:
        return "Unknown"

    band_width = reference_high - reference_low
    if band_width <= 0:
        return "Unknown"

    if value < reference_low:
        return "Critical" if (reference_low - value) > (0.5 * band_width) else "Low"
    if value > reference_high:
        return "Critical" if (value - reference_high) > (0.5 * band_width) else "High"
    return "Normal"
