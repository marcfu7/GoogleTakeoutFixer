import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from config import TAKEOUT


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


def scan_json_files():
    return sorted(TAKEOUT.rglob("*.json"))
