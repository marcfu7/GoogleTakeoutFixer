import argparse
import json
import sys
import time
from pathlib import Path

from config import (
    EXIFTOOL,
    KNOWN_NON_MEDIA_JSON,
    PROGRESS_UPDATE_INTERVAL,
    RESUME_SAVE_INTERVAL,
    TAKEOUT,
)
from healthcheck import health_check
from logger import create_log_file
from matcher import find_media
from metadata import ExifToolSession, already_correct, write_dates
from progress import show_progress
from resume import (
    clear_resume_state,
    find_resume_start_index,
    load_resume_state,
    save_resume_state,
)
from utils import get_google_date, is_google_media_json, scan_json_files


def process_files(resume=False):
    if not TAKEOUT.exists():
        print(f"ERROR: Takeout folder not found: {TAKEOUT}")
        sys.exit(1)

    if not EXIFTOOL.exists():
        print(f"ERROR: ExifTool not found: {EXIFTOOL}")
        sys.exit(1)

    json_files = scan_json_files()
    resume_state = load_resume_state() if resume else None
    start_index = find_resume_start_index(json_files, resume_state)
    total = len(json_files)

    updated = resume_state.get("updated", 0) if resume_state else 0
    already = resume_state.get("already", 0) if resume_state else 0
    skipped = resume_state.get("skipped", 0) if resume_state else 0
    missing = resume_state.get("missing", 0) if resume_state else 0
    failed = resume_state.get("failed", 0) if resume_state else 0
    renamed = resume_state.get("renamed", 0) if resume_state else 0

    previous_elapsed = (
        resume_state.get("session_elapsed", 0.0)
        if resume_state
        else 0.0
    )
    processed = 0

    log_path, log = create_log_file(total, TAKEOUT, EXIFTOOL)
    start_time = time.time()

    with log, ExifToolSession() as exiftool_session:
        for json_path in json_files[start_index:]:
            processed += 1
            display_processed = start_index + processed

            if display_processed == 1 or display_processed == total or display_processed % PROGRESS_UPDATE_INTERVAL == 0:
                show_progress(
                    display_processed,
                    total,
                    updated,
                    already,
                    skipped,
                    missing,
                    failed,
                    json_path.name,
                )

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

            if already_correct(media, date, exiftool_session):
                already += 1
                log.write(f"ALREADY CORRECT: {media}\n")
                if display_processed == total or display_processed % RESUME_SAVE_INTERVAL == 0:
                    save_resume_state(
                        json_path,
                        updated,
                        already,
                        skipped,
                        missing,
                        failed,
                        renamed,
                        previous_elapsed + (time.time() - start_time),
                    )

                continue

            ok, err = write_dates(media, date, exiftool_session)

            if ok:
                updated += 1
                log.write(f"UPDATED: {media}\n")
                
                if display_processed == total or display_processed % RESUME_SAVE_INTERVAL == 0:
                    save_resume_state(
                        json_path,
                        updated,
                        already,
                        skipped,
                        missing,
                        failed,
                        renamed,
                        previous_elapsed + (time.time() - start_time),
                    )
            else:
                failed += 1
                log.write(f"FAILED: {media}\n")

                if err:
                    log.write(f"Reason: {err}\n")

                log.write("\n")

        elapsed = previous_elapsed + (time.time() - start_time)

        minutes = int(elapsed // 60)
        seconds = elapsed % 60

        if minutes:
            elapsed_text = (
                f"{minutes} minute{'s' if minutes != 1 else ''} "
                f"{seconds:.1f} seconds"
            )
        else:
            elapsed_text = f"{seconds:.1f} seconds"

        files_per_second = processed / elapsed if elapsed else 0
        milliseconds_per_file = (elapsed / processed) * 1000 if processed else 0

        log.write("\nDONE\n")
        log.write("====\n")
        log.write(f"Updated: {updated}\n")
        log.write(f"Already correct: {already}\n")
        log.write(f"Renamed fake JPG/PNG to WEBP: {renamed}\n")
        log.write(f"Missing media: {missing}\n")
        log.write(f"Skipped JSON: {skipped}\n")
        log.write(f"Failed: {failed}\n")
        log.write(f"Elapsed time: {elapsed_text}\n")
        log.write(f"Files per second: {files_per_second:.2f}\n")
        log.write(f"Milliseconds per file: {milliseconds_per_file:.2f}\n")
        
    clear_resume_state()

    show_progress(
        total,
        total,
        updated,
        already,
        skipped,
        missing,
        failed,
        "Complete",
    )

    print()
    print("DONE")
    print("====")
    print(f"Updated: {updated}")
    print(f"Already correct: {already}")
    print(f"Renamed fake JPG/PNG to WEBP: {renamed}")
    print(f"Missing media: {missing}")
    print(f"Skipped JSON: {skipped}")
    print(f"Failed: {failed}")
    print()
    print("Performance")
    print("-----------")
    print(f"Elapsed time: {elapsed_text}")
    print(f"Files per second: {files_per_second:.2f}")
    print(f"Milliseconds per file: {milliseconds_per_file:.2f}")
    print()
    print(f"Log saved to: {log_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Google Takeout media timestamp fixer"
    )

    parser.add_argument(
        "--check",
        action="store_true",
        help="Run health check only. No files will be modified.",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume processing from the last completed file.",
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Analyze the Takeout structure without modifying files.",
    )


    args = parser.parse_args()

    if args.check:
        health_check()

    elif args.resume:
        resume_state = load_resume_state()

        print("Resume Mode")
        print("===========")

        if resume_state:
            print(f"Resuming after: {Path(resume_state['last_completed_file']).name}")
            print()

        process_files(resume=True)

    elif args.analyze:
        print("Analyze Mode")
        print("============")
        print()
        print("Not implemented yet.")

    else:
        process_files()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("Interrupted by user.")
        print("Progress has been saved.")
        print()
        print("Resume with:")
        print("python GoogleTakeoutFixer.py --resume")