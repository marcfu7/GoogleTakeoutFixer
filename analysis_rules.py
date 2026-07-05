"""Analysis rules for interpreting Google Photos Takeout structure.

This module stores project knowledge about expected Google Photos Takeout
patterns. The goal is to keep interpretation rules separate from raw scanning.
"""


def assess_sidecar_coverage(coverage_ratio):
    if coverage_ratio >= 0.95:
        return "Complete sidecar coverage"

    if coverage_ratio >= 0.75:
        return "Typical Google Photos export"

    if coverage_ratio >= 0.50:
        return "Reduced sidecar coverage"

    return "Unexpectedly low sidecar coverage"