from pathlib import Path


PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov"}


def run_analyze(root_path):
    root = Path(root_path)

    photo_count = 0
    video_count = 0
    json_count = 0

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        suffix = path.suffix.lower()

        if suffix in PHOTO_EXTENSIONS:
            photo_count += 1
        elif suffix in VIDEO_EXTENSIONS:
            video_count += 1
        elif suffix == ".json":
            json_count += 1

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
    print("JSON")
    print("----")
    print(f"JSON files: {json_count}")