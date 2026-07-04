# Google Photos Takeout Format

This document describes every JSON format currently identified in a Google Photos Takeout and how GoogleTakeoutFixer handles each one.

Status Legend

- ✅ Supported
- 🚧 Planned
- ❌ Not Supported
- ❓ Unknown

---

## 1. Media Sidecar JSON

**Filename pattern**

```
<media filename>.supplemental-metadata.json
```

Examples

```
IMG_1234.jpg.supplemental-metadata.json
VID_5678.mp4.supplemental-metadata.json
```

Status

✅ Supported

Purpose

Contains metadata belonging to a single photo or video.

Important fields

- photoTakenTime
- creationTime
- geoData
- people (if present)

Current support

- Restores original timestamps
- Supports photos and videos
- Supports truncated JSON filenames
- Used by Health Check
- Used by Resume Mode

---

## 2. Album Metadata

Filename

```
metadata.json
```

Example

```json
{
  "title": "mans...",
  "description": "",
  "access": "protected",
  "date": {
    "timestamp": "1773525911",
    "formatted": "14 Mar 2026, 22:05:11 UTC"
  }
}
```

Status

🚧 Investigating

Purpose

Appears to describe an album rather than a media file.

Known fields

- title
- description
- access
- date.timestamp
- date.formatted

Potential future support

- Album reports
- Album recreation
- Album export

---

## 3. Remember List

Filename

```
remember-list.json
```

Example

```json
{
  "entries": [
    {
      "text": "Mans ❤️ is your husband"
    }
  ]
}
```

Status

🚧 Investigating

Purpose

Appears to store Google Photos relationship information used by the People/Memories feature.

Known fields

- entries[]
- entries[].text

Potential future support

- Relationship reports
- Local archive of Google Photos relationship metadata

---

## Unknown JSON Types

None currently identified.