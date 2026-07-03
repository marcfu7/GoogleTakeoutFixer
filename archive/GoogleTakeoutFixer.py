import json
import subprocess
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime, timezone

VERSION = "2.1.0-dev"

TAKEOUT = Path(r"D:\Takeout\Google Photos")
EXIFTOOL = Path(r"D:\Takeout\ExifTool\exiftool.exe")

MEDIA_EXTS = [".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif", ".mp4", ".mov", ".avi", ".mkv", ".3gp"]

KNOWN_NON_MEDIA_JSON = {"metadata.json", "remember-list.json"}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def is_google_media_json(data):
    return "photoTakenTime" in data or "creationTime" in data


def get_google_date(data):
    timestamp = data.get("photoTakenTime", {}).get("timestamp") or data.get("creationTime", {}).get("timestamp")
    if not timestamp:
        return None
    return datetime.fromtimestamp(int(timestamp), timezone.utc).strftime("%Y:%m:%d %H:%M:%S")


def is_webp_file(path):
    try:
        with open(path, "rb") as f:
            header = f.read(12)
        return header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    except Exception:
        return False


def rename_fake_webp(path, dry_run=False):
    if path.suffix.lower() in [".jpg", ".jpeg", ".png"] and is_webp_file(path):
        new_path = path.with_suffix(".webp")
        if new_path.exists():
            return new_path, False
        if not dry_run:
            path.rename(new_path)
        return new_path, True
    return path, False


def media_from_json_filename(json_path):
    name = json_path.name
    lower = name.lower()

    for ext in MEDIA_EXTS:
        marker = ext + "."
        idx = lower.find(marker)

        if idx != -1:
            base_name = name[:idx]
            media_name = name[:idx + len(ext)]

            # Normal case:
            # photo.jpg.supplemental.json -> photo.jpg
            normal_media = json_path.parent / media_name

            # Duplicate case:
            # video.mp4.supplemen(1).json -> video(1).mp4
            after_ext = name[idx + len(ext):]
            duplicate_media = None

            if "(1)" in after_ext:
                duplicate_media = json_path.parent / f"{base_name}(1){ext}"

            if duplicate_media and duplicate_media.exists():
                return duplicate_media

            return normal_media

    return None


def possible_title_variants(title):
    variants = []
    if not title:
        return variants

    p = Path(title)
    variants.append(p)

    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]:
        variants.append(Path(str(p)[:-len(p.suffix)]))

    stem = p.stem
    suffix = p.suffix

    if stem.endswith("_0"):
        variants.append(Path(stem[:-2] + suffix))

    if "_0." in title:
        variants.append(Path(title.replace("_0.", "_.")))

    return variants


def expand_candidate(c):
    out = [c]
    if c.suffix.lower() == ".webp":
        out.extend([c.with_suffix(".jpg"), c.with_suffix(".jpeg"), c.with_suffix(".png")])
    if c.suffix.lower() in [".jpg", ".jpeg", ".png"]:
        out.append(c.with_suffix(".webp"))
    return out


def find_media(json_path, data, dry_run=False):
    candidates = []

    from_name = media_from_json_filename(json_path)
    if from_name:
        candidates.append(from_name)

    title = data.get("title")
    for variant in possible_title_variants(title):
        candidates.append(json_path.parent / variant)

    for ext in MEDIA_EXTS:
        candidates.append(json_path.parent / (json_path.stem + ext))
        candidates.append(json_path.parent / (json_path.stem + "_" + ext))

    expanded = []
    for c in candidates:
        expanded.extend(expand_candidate(Path(c)))

    seen = set()
    for c in expanded:
        if c in seen:
            continue
        seen.add(c)

        if c.exists():
            return rename_fake_webp(c, dry_run=dry_run)

    return None, False


def remove_exiftool_temp(media):
    tmp = Path(str(media) + "_exiftool_tmp")
    if tmp.exists():
        try:
            tmp.unlink()
            return True
        except Exception:
            return False
    return False


def exiftool_with_retry(args, attempts=3):
    last_result = None
    for attempt in range(1, attempts + 1):
        last_result = run(args)
        if last_result.returncode == 0:
            return last_result
        time.sleep(0.5)
    return last_result


def already_correct(media, date):
    args = [
        str(EXIFTOOL),
        "-a",
        "-G1",
        "-time:all",
        str(media),
    ]

    result = exiftool_with_retry(args)

    if result.returncode != 0:
        return False

    text = result.stdout

    has_target_date = date in text
    has_file_modified = "File Modification Date/Time" in text and date in text

    return has_target_date and has_file_modified


def write_dates(media, date):
    media, _ = rename_fake_webp(media)
    remove_exiftool_temp(media)

    args = [
        str(EXIFTOOL),
        f"-DateTimeOriginal={date}",
        f"-CreateDate={date}",
        f"-ModifyDate={date}",
        f"-QuickTime:CreateDate={date}",
        f"-QuickTime:ModifyDate={date}",
        f"-MediaCreateDate={date}",
        f"-MediaModifyDate={date}",
        f"-TrackCreateDate={date}",
        f"-TrackModifyDate={date}",
        f"-FileModifyDate={date}",
        f"-FileCreateDate={date}",
        "-overwrite_original",
        str(media),
    ]

    result = exiftool_with_retry(args)
    return result.returncode == 0, result.stderr.strip()


def show_progress(processed, total, updated, already, skipped, missing, failed, current):
    percent = ((processed / total) * 100) if total else 100

    print("\033[2J\033[H", end="")
    print(f"Google Takeout Fixer v{VERSION}")
    print("=" * 36)
    print()
    print(
        f"Progress: {percent:.1f}%  |  "
        f"Processed: {processed} / {total}  |  "
        f"Updated: {updated}  |  "
        f"Already correct: {already}  |  "
        f"Skipped: {skipped}  |  "
        f"Missing: {missing}  |  "
        f"Failed: {failed}"
    )
    print()
    print(f"Current: {current}")


def scan_json_files():
    return sorted(TAKEOUT.rglob("*.json"))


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


def process_files():
    if not TAKEOUT.exists():
        print(f"ERROR: Takeout folder not found: {TAKEOUT}")
        sys.exit(1)

    if not EXIFTOOL.exists():
        print(f"ERROR: ExifTool not found: {EXIFTOOL}")
        sys.exit(1)

    json_files = scan_json_files()
    total = len(json_files)

    updated = 0
    already = 0
    skipped = 0
    missing = 0
    failed = 0
    renamed = 0
    processed = 0

    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    log_path = logs_dir / f"TakeoutFix_v{VERSION.replace('.', '_').replace('-', '_')}_log.txt"
    start_time = time.time()

    with log_path.open("w", encoding="utf-8") as log:
        log.write(f"Google Takeout Fixer v{VERSION}\n")
        log.write("=" * 36 + "\n")
        log.write(f"Takeout folder: {TAKEOUT}\n")
        log.write(f"ExifTool: {EXIFTOOL}\n")
        log.write(f"JSON files: {total}\n\n")

        for json_path in json_files:
            processed += 1
            show_progress(processed, total, updated, already, skipped, missing, failed, json_path.name)

            if json_path.name.lower() in KNOWN_NON_MEDIA_JSON:
                skipped += 1
                log.write(f"SKIPPED KNOWN NON-MEDIA JSON: {json_path}\n\n")
                continue

            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
            except Exception as e:
                skipped += 1
                log.write(f"SKIPPED JSON READ ERROR: {json_path}\nReason: {e}\n\n")
                continue

            if not is_google_media_json(data):
                skipped += 1
                log.write(f"SKIPPED NON-GOOGLE MEDIA JSON: {json_path}\n\n")
                continue

            date = get_google_date(data)
            if not date:
                skipped += 1
                log.write(f"SKIPPED NO DATE: {json_path}\n\n")
                continue

            media, was_renamed = find_media(json_path, data)

            if not media:
                missing += 1
                log.write(f"MISSING MEDIA: {json_path}\n\n")
                continue

            if was_renamed:
                renamed += 1
                log.write(f"RENAMED FAKE WEBP: {media}\n\n")

            if already_correct(media, date):
                already += 1
                log.write(f"ALREADY CORRECT: {media}\n")
                continue

            ok, err = write_dates(media, date)

            if ok:
                updated += 1
                log.write(f"UPDATED: {media}\n")
            else:
                failed += 1
                log.write(f"FAILED: {media}\n")
                if err:
                    log.write(f"Reason: {err}\n")
                log.write("\n")

        elapsed = time.time() - start_time

        log.write("\nDONE\n")
        log.write("====\n")
        log.write(f"Updated: {updated}\n")
        log.write(f"Already correct: {already}\n")
        log.write(f"Renamed fake JPG/PNG to WEBP: {renamed}\n")
        log.write(f"Missing media: {missing}\n")
        log.write(f"Skipped JSON: {skipped}\n")
        log.write(f"Failed: {failed}\n")
        log.write(f"Elapsed seconds: {elapsed:.1f}\n")

    show_progress(processed, total, updated, already, skipped, missing, failed, "Complete")

    print()
    print("DONE")
    print("====")
    print(f"Updated: {updated}")
    print(f"Already correct: {already}")
    print(f"Renamed fake JPG/PNG to WEBP: {renamed}")
    print(f"Missing media: {missing}")
    print(f"Skipped JSON: {skipped}")
    print(f"Failed: {failed}")
    print(f"Log saved to: {log_path}")


def main():
    parser = argparse.ArgumentParser(description="Google Takeout media timestamp fixer")
    parser.add_argument("--check", action="store_true", help="Run health check only. No files will be modified.")

    args = parser.parse_args()

    if args.check:
        health_check()
    else:
        process_files()


if __name__ == "__main__":
    main()