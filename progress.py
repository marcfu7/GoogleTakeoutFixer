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
