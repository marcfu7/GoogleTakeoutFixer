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


def save_resume_state(processed, current_file):
    RESUME_FILE.parent.mkdir(exist_ok=True)

    state = {
        "processed": processed,
        "current_file": str(current_file),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    RESUME_FILE.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )


def clear_resume_state():
    if RESUME_FILE.exists():
        RESUME_FILE.unlink()