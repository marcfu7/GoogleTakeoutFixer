import json
from pathlib import Path

from utils import is_google_media_json


PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov"}


def show_analyze_progress(current, total, filename):
    percent = (current / total) * 100 if total else 100

    print(
        f"\rAnalyzing: {current:,}/{total:,} "
        f"({percent:5.1f}%)  {filename[:40]:40}",
        end="",
        flush=True,
    )


def run_analyze(root_path):
    root = Path(root_path)

    photo_count = 0
    video_count = 0
    media_json_count = 0
    album_json_count = 0
    remember_list_count = 0
    unknown_json_count = 0

    files = [path for path in root.rglob("*") if path.is_file()]
    total = len(files)

    for index, path in enumerate(files, start=1):
        if index == 1 or index == total or index % 100 == 0:
            show_analyze_progress(index, total, path.name)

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
                    if path.name.lower() == "metadata.json":
                        album_json_count += 1
                    elif path.name.lower() == "remember-list.json":
                        remember_list_count += 1
                    else:
                        unknown_json_count += 1

            except Exception:
                unknown_json_count_json_count += 1

    print()
    print()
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
    print(f"Albums: {album_json_count}")
    print(f"Remember lists: {remember_list_count}")
    print(f"Unknown JSON: {unknown_json_count}")