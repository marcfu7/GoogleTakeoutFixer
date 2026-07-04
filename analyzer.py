from pathlib import Path
from utils import is_google_media_json
import json


PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov"}


def run_analyze(root_path):
    root = Path(root_path)

    photo_count = 0
    video_count = 0
    media_json_count = 0
    other_json_count = 0

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        suffix = path.suffix.lower()

        if suffix in PHOTO_EXTENSIONS:
            photo_count += 1
        elif suffix in VIDEO_EXTENSIONS:
            video_count += 1
        elif suffix == ".json":
            try:
                data = json.loads(path.read_text(encoding="utf-8"))

                if is_google_media_json(data):
                    media_json_count += 1
                else:
                    other_json_count += 1

            except Exception:
                other_json_count += 1

    print("Google Photos Takeout Analysis")
    print("==============================")
    print()
    print(f"Root: {root}")
    print()
    print("Media")
    print("-----")
    print(f"Photos: {photo_count}")
    print(f"Videos: {video_count}")
    print()
    print("Metadata")
    print("--------")
    print(f"Media JSON: {media_json_count}")
    print(f"Other JSON: {other_json_count}")