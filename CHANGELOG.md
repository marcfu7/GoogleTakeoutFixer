# Changelog

## 2.6.0-dev

### Added
- Added Analyze Mode foundation via `--analyze`.
- Added `analyzer.py` module.
- Added media and JSON counting in Analyze Mode.
- Added Analyze Mode progress display.
- Added Analyze Mode library date range reporting.
- Added Analyze Mode integrity summary for media files without JSON.
- Added clearer Analyze Mode review status reasons.
- Added album metadata display in Analyze Mode.
- Added album media statistics to Analyze Mode, including media item, photo, and video counts for detected album folders.
- Added album integrity analysis to Analyze Mode, including sidecar coverage ratio and Clean / Partial / Broken album classification.
- Added folder statistics to Analyze Mode, including per-folder media, photo, video, JSON, and sidecar counts.
- Added Folder Intelligence v1, classifying folders based on their contents rather than folder names.
- Added migration readiness status to Analyze Mode.
- Updated migration readiness to account for album integrity, reporting "Ready with limitations" when album metadata coverage is partial.
- Added Folder Integrity v2, including per-folder sidecar coverage ratio and Clean / Partial / Broken integrity classification.
- Added `analysis_rules.py` as the first Analyze Mode knowledge-base module.
- Added sidecar coverage assessment so Analyze Mode can distinguish typical Google Photos exports from reduced or unexpectedly low sidecar coverage.
- Added confidence levels to folder sidecar coverage assessments.
- Added Metadata Intelligence v1 to Analyze Mode, including people tag, description, GPS, WhatsApp, camera, and edited media counters.
- Added Timeline Intelligence v1 to Analyze Mode, showing media counts by year.
- Added largest-year insight to Timeline Intelligence.

### Changed
- Refactored Analyze Mode scanning into helper functions.
- Renamed "Media without JSON" to "Media without dedicated JSON" in Analyze Mode for improved accuracy.
- Increased Analyze Mode report label width for improved alignment of longer statistic names.
- Added the initial Migration Readiness framework to Analyze Mode.
- Analyze Mode now reports a basic migration assessment for supported gallery platforms based on integrity checks.
- Refactored MigrationTarget to use flexible status values instead of a boolean readiness flag, preparing Analyze Mode for destination-specific migration assessments.

## 2.3.0

### Added
- ExifTool stay-open mode.
- ~30× performance improvement.
- Live Health Check progress.
- ExifTool session abstraction.

## 2.3.0-dev

### Planned
- Improve performance with ExifTool stay-open mode.
- Reduce repeated ExifTool process startups.
- Preserve existing behaviour.

## 2.1.0 - 2026-07-03

### Added
- Health Check mode
- Idempotent processing
- Fake WEBP detection
- Improved duplicate matching
- Detailed logging
- Progress display

### Changed
- Refactored project into modules.
- Improved repository structure.
- Added Git version control.

- Refactored the project into separate modules.
- Preserved existing behaviour.
- Confirmed health check passes with zero missing media and zero failed files.