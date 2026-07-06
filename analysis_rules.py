"""Analysis rules for interpreting Google Photos Takeout structure.

This module stores project knowledge about expected Google Photos Takeout
patterns. The goal is to keep interpretation rules separate from raw scanning.
"""


def assess_sidecar_coverage(coverage_ratio):
    if coverage_ratio >= 0.95:
        return (
            "Complete sidecar coverage",
            "High",
        )

    if coverage_ratio >= 0.75:
        return (
            "Typical Google Photos export",
            "Medium",
        )

    if coverage_ratio >= 0.50:
        return (
            "Reduced sidecar coverage",
            "Medium",
        )

    return (
        "Unexpectedly low sidecar coverage",
        "Low",
    )


def build_recommendations(result):
    recommendations = []

    if result.missing_media == 0:
        recommendations.append(
            "✓ No orphaned media metadata detected."
        )
    else:
        recommendations.append(
            f"⚠ {result.missing_media:,} media JSON files have no matching media."
        )

    if result.unknown_json == 0:
        recommendations.append(
            "✓ No unknown JSON files detected."
        )
    else:
        recommendations.append(
            "⚠ Review unknown JSON files before migration."
        )

    if result.albums == 0:
        recommendations.append(
            "ℹ No user-created albums detected."
        )

    if result.whatsapp_media > 0:
        recommendations.append(
            f"ℹ {result.whatsapp_media:,} WhatsApp media items detected."
        )

    return recommendations
