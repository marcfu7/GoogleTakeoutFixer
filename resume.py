import json
from datetime import datetime, timezone

from config import RESUME_FILE


def load_resume_state():
    if not RESUME_FILE.exists():
        return None

    try:
        return json.loads(RESUME_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def save_resume_state(
    last_completed_file,
    updated,
    already,
    skipped,
    missing,
    failed,
    renamed,
    elapsed,
):
    RESUME_FILE.parent.mkdir(exist_ok=True)

    state = {
        "last_completed_file": str(last_completed_file),
        "updated": updated,
        "already": already,
        "skipped": skipped,
        "missing": missing,
        "failed": failed,
        "renamed": renamed,
        "session_elapsed": elapsed,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    RESUME_FILE.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )


def clear_resume_state():
    if RESUME_FILE.exists():
        RESUME_FILE.unlink()


def find_resume_start_index(json_files, resume_state):
    if not resume_state:
        return 0

    last_completed_file = resume_state.get("last_completed_file")

    if not last_completed_file:
        return 0

    for index, json_path in enumerate(json_files):
        if str(json_path) == last_completed_file:
            return index + 1

    return 0