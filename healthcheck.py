import json

from config import EXIFTOOL, KNOWN_NON_MEDIA_JSON, TAKEOUT, VERSION
from matcher import find_media
from utils import get_google_date, is_google_media_json, scan_json_files


def health_check():
    json_files = scan_json_files()

    matched = 0
    missing = 0
    skipped = 0
    fake_webp = 0
    no_date = 0
    read_errors = 0

    print(f"Google Takeout Fixer v{VERSION}")
    print("=" * 36)
    print()
    print("Mode: Health Check")
    print()
    print(f"Takeout folder: {TAKEOUT}")
    print(f"ExifTool:       {EXIFTOOL}")
    print(f"JSON files:     {len(json_files)}")
    print()

    for json_path in json_files:
        if json_path.name.lower() in KNOWN_NON_MEDIA_JSON:
            skipped += 1
            continue

        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception:
            read_errors += 1
            skipped += 1
            continue

        if not is_google_media_json(data):
            skipped += 1
            continue

        date = get_google_date(data)
        if not date:
            no_date += 1
            skipped += 1
            continue

        media, would_rename = find_media(json_path, data, dry_run=True)

        if not media:
            missing += 1
            continue

        matched += 1

        if would_rename:
            fake_webp += 1

    print("Health Check Results")
    print("--------------------")
    print(f"Matched media:       {matched}")
    print(f"Known/skipped JSON:  {skipped}")
    print(f"Missing media:       {missing}")
    print(f"Fake WEBP detected:  {fake_webp}")
    print(f"JSON read errors:    {read_errors}")
    print(f"JSON with no date:   {no_date}")
    print()

    if missing == 0 and read_errors == 0:
        print("Status: READY TO PROCESS")
    else:
        print("Status: REVIEW NEEDED")
