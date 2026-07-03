from config import VERSION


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


def show_health_progress(
    checked,
    total,
    matched,
    skipped,
    missing,
    fake_webp,
    read_errors,
    no_date,
    current,
):
    percent = ((checked / total) * 100) if total else 100

    print("\033[2J\033[H", end="")
    print(f"Google Takeout Fixer v{VERSION}")
    print("=" * 36)
    print()

    print("Mode: Health Check")
    print()

    print(
        f"Progress: {percent:.1f}%  |  "
        f"Checked: {checked} / {total}"
    )

    print()
    print(f"Matched:      {matched}")
    print(f"Skipped:      {skipped}")
    print(f"Missing:      {missing}")
    print(f"Fake WEBP:    {fake_webp}")
    print(f"Read Errors:  {read_errors}")
    print(f"No Date:      {no_date}")
    print()
    print(f"Current: {current}")