import json
from datetime import datetime, timezone
from pathlib import Path

from analysis_models import (
    Album,
    AnalysisResult,
    Folder,
    MigrationTarget,
    RememberRelationship,
)
from analysis_rules import (
    assess_sidecar_coverage,
    build_recommendations,
)
from matcher import find_media
from utils import is_google_media_json


PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov"}


def print_stat(label, value):
    if isinstance(value, int):
        value = f"{value:,}"

    print(f"{label:.<34}{value}")


def show_analyze_progress(current, total, filename):
    percent = (current / total) * 100 if total else 100

    print(
        f"\rAnalyzing: {current:,}/{total:,} "
        f"({percent:5.1f}%)  {filename[:40]:40}",
        end="",
        flush=True,
    )


def add_unknown_json(path, root, result):
    result.unknown_json += 1
    result.unknown_files.append(path.relative_to(root))


def process_json(path, root, result):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))

        if is_google_media_json(data):
            result.media_json += 1

            media, _ = find_media(path, data, dry_run=True)

            if not media:
                result.missing_media += 1

            if data.get("people"):
                result.people_tags += 1

            if data.get("description"):
                result.descriptions += 1

            geo = data.get("geoData", {})
            if (
                geo.get("latitude", 0.0) != 0.0
                or geo.get("longitude", 0.0) != 0.0
            ):
                result.gps_locations += 1

            origin = data.get("googlePhotosOrigin", {})
            if "mobileUpload" in origin:
                folder = (
                    origin["mobileUpload"]
                    .get("deviceFolder", {})
                    .get("localFolderName", "")
                )

                if folder.lower() == "whatsapp":
                    result.whatsapp_media += 1
                else:
                    result.camera_media += 1

            if data.get("googlePhotosOrigin", {}).get("webUpload"):
                result.edited_media += 1

            timestamp = (
                data.get("photoTakenTime", {})
                .get("timestamp")
            )

            if timestamp:
                timestamp = int(timestamp)

                year = datetime.fromtimestamp(
                    timestamp,
                    tz=timezone.utc,
                ).year

                result.timeline[year] = (
                    result.timeline.get(year, 0) + 1
                )

                if (
                    result.library.oldest_timestamp is None
                    or timestamp < result.library.oldest_timestamp
                ):
                    result.library.oldest_timestamp = timestamp

                if (
                    result.library.newest_timestamp is None
                    or timestamp > result.library.newest_timestamp
                ):
                    result.library.newest_timestamp = timestamp

        else:
            if path.name.lower() == "metadata.json":
                result.albums += 1

                album_files = list(path.parent.iterdir())

                media_files = [
                    file_path
                    for file_path in album_files
                    if (
                        file_path.is_file()
                        and file_path.suffix.lower()
                        in PHOTO_EXTENSIONS | VIDEO_EXTENSIONS
                    )
                ]

                sidecars = [
                    file_path
                    for file_path in album_files
                    if (
                        file_path.is_file()
                        and file_path.name.endswith(
                            ".supplemental-metadata.json"
                        )
                    )
                ]

                photos = sum(
                    1
                    for file_path in media_files
                    if file_path.suffix.lower() in PHOTO_EXTENSIONS
                )

                videos = sum(
                    1
                    for file_path in media_files
                    if file_path.suffix.lower() in VIDEO_EXTENSIONS
                )

                media_count = len(media_files)
                sidecar_count = len(sidecars)

                coverage = (
                    sidecar_count / media_count
                    if media_count > 0
                    else 0.0
                )

                album = Album(
                    title=data.get("title", "(Untitled album)"),
                    description=data.get("description", ""),
                    access=data.get("access", ""),
                    timestamp=int(
                        data.get("date", {})
                        .get("timestamp", 0)
                    ),
                    media_items=media_count,
                    photos=photos,
                    videos=videos,
                    sidecar_json=sidecar_count,
                    media_files=media_count,
                    coverage_ratio=coverage,
                )

                result.albums_found.append(album)
                result.album_names.append(album.title)

            elif path.name.lower() == "remember-list.json":
                result.remember_lists += 1

                entries = data.get("entries", [])
                if isinstance(entries, list):
                    for entry in entries:
                        if isinstance(entry, dict):
                            text = entry.get("text")
                            if text:
                                result.remember_relationships.append(
                                    RememberRelationship(text=text)
                                )

            else:
                add_unknown_json(path, root, result)

    except Exception:
        add_unknown_json(path, root, result)


def scan_files(root, files, result):
    total = len(files)

    folder_map = {}
    filename_counts = {}

    for index, path in enumerate(files, start=1):
        if index == 1 or index == total or index % 100 == 0:
            show_analyze_progress(index, total, path.name)

        suffix = path.suffix.lower()

        name = path.name.lower()
        filename_counts[name] = filename_counts.get(name, 0) + 1

        folder_key = path.parent

        if folder_key not in folder_map:
            folder_map[folder_key] = Folder(
                name=path.parent.name,
                path=str(path.parent.relative_to(root)),
            )

        folder = folder_map[folder_key]

        if suffix in PHOTO_EXTENSIONS:
            folder.media_items += 1
            folder.photos += 1

        elif suffix in VIDEO_EXTENSIONS:
            folder.media_items += 1
            folder.videos += 1

        elif suffix == ".json":
            folder.json_files += 1

            if name == "metadata.json":
                folder.metadata_json += 1
                folder.is_album = True

            elif name == "remember-list.json":
                folder.remember_lists += 1

            elif name.endswith(".supplemental-metadata.json"):
                folder.media_json += 1

            else:
                folder.unknown_json += 1

        if suffix in {".jpg", ".jpeg"}:
            result.media_files += 1
            result.jpg += 1

        elif suffix == ".png":
            result.media_files += 1
            result.png += 1

        elif suffix == ".webp":
            result.media_files += 1
            result.webp += 1

        elif suffix == ".heic":
            result.media_files += 1
            result.heic += 1

        elif suffix == ".gif":
            result.media_files += 1
            result.gif += 1

        elif suffix == ".mp4":
            result.media_files += 1
            result.mp4 += 1

        elif suffix == ".mov":
            result.media_files += 1
            result.mov += 1

        elif suffix == ".json":
            process_json(path, root, result)

    result.media_without_json = (
        result.media_files - result.media_json
    )

    for folder in folder_map.values():
        folder.folder_type = get_folder_type(folder)
        folder.integrity = get_folder_integrity(folder)
        folder.assessment, folder.confidence = assess_sidecar_coverage(
            folder.coverage_ratio
        )

    result.folders_found = sorted(
        folder_map.values(),
        key=lambda folder: folder.media_items,
        reverse=True,
    )

    duplicates = []

    for name, count in filename_counts.items():
        if count > 1:
            duplicates.append((name, count))

    result.duplicate_media = sorted(
        duplicates,
        key=lambda item: item[1],
        reverse=True,
    )

    result.duplicate_filenames = len(result.duplicate_media)


def get_folder_type(folder):
    if folder.is_album:
        return "User Album"

    if (
        folder.media_items > 0
        and folder.media_json > 0
        and folder.metadata_json == 0
    ):
        return "Google Media Folder"

    if folder.media_items == 0 and folder.json_files > 0:
        return "Metadata Folder"

    return "Unknown"


def get_folder_integrity(folder):
    if folder.media_items == 0:
        return "Empty"

    coverage = (
        folder.media_json / folder.media_items
        if folder.media_items > 0
        else 0.0
    )

    folder.coverage_ratio = coverage

    if coverage >= 0.95:
        return "Clean"

    if coverage >= 0.50:
        return "Partial"

    return "Broken"


def get_album_integrity_status(album):
    if album.media_files == 0:
        return "Empty"

    if album.coverage_ratio >= 0.95:
        return "Clean"

    if album.coverage_ratio >= 0.5:
        return "Partial"

    return "Broken"


def print_summary(root, result):
    print()
    print()
    print("Google Photos Takeout Analysis")
    print("==============================")
    print()
    print(f"Root: {root}")
    print()

    photos = (
        result.jpg
        + result.png
        + result.webp
        + result.heic
        + result.gif
    )

    videos = result.mp4 + result.mov

    print("Media")
    print("-----")
    print_stat("Photos", photos)
    print_stat("Videos", videos)
    print()

    print_stat("JPG/JPEG", result.jpg)
    print_stat("PNG", result.png)
    print_stat("WEBP", result.webp)
    print_stat("HEIC", result.heic)
    print_stat("GIF", result.gif)
    print_stat("MP4", result.mp4)
    print_stat("MOV", result.mov)

    print()
    print("Metadata")
    print("--------")
    print_stat("Media JSON", result.media_json)
    print_stat("Albums", result.albums)
    print_stat("Remember lists", result.remember_lists)

    print()
    print("Metadata Intelligence")
    print("---------------------")
    print_stat("People tags", result.people_tags)
    print_stat("Descriptions", result.descriptions)
    print_stat("GPS locations", result.gps_locations)
    print_stat("WhatsApp media", result.whatsapp_media)
    print_stat("Camera media", result.camera_media)
    print_stat("Edited media", result.edited_media)

    print()
    print("Integrity")
    print("---------")
    print_stat("Media files", result.media_files)
    print_stat("Media JSON", result.media_json)
    print_stat(
        "Media without dedicated JSON",
        result.media_without_json,
    )
    print_stat("Missing media", result.missing_media)
    print_stat("Unknown JSON", result.unknown_json)
    print_stat(
        "Duplicate filenames",
        result.duplicate_filenames,
    )

    if result.folders_found:
        print()
        print("Folders")
        print("-------")

        for folder in result.folders_found:
            if folder.media_items == 0:
                continue

            print()
            print(folder.name)
            print(f"    Type         : {folder.folder_type}")
            print(f"    Media        : {folder.media_items}")
            print(f"    Photos       : {folder.photos}")
            print(f"    Videos       : {folder.videos}")
            print(f"    JSON files   : {folder.json_files}")
            print(f"    Sidecars     : {folder.media_json}")
            print(f"    Coverage     : {folder.coverage_ratio:.2f}")
            print(f"    Integrity    : {folder.integrity}")
            print(f"    Assessment   : {folder.assessment}")
            print(f"    Confidence   : {folder.confidence}")

    if result.albums_found:
        print()
        print("Albums")
        print("------")

        for album in result.albums_found:
            print()
            print(album.title)

            if album.description:
                print(f"    Description : {album.description}")

            if album.access:
                print(f"    Access      : {album.access}")

            if album.timestamp:
                created = datetime.fromtimestamp(
                    album.timestamp,
                    tz=timezone.utc,
                ).strftime("%d %b %Y")

                print(f"    Created     : {created}")

            status = get_album_integrity_status(album)

            print(f"    Media items : {album.media_items}")
            print(f"    Photos      : {album.photos}")
            print(f"    Videos      : {album.videos}")
            print(f"    Sidecars    : {album.sidecar_json}")
            print(f"    Coverage     : {album.coverage_ratio:.2f}")
            print(f"    Integrity   : {status}")

    if result.remember_relationships:
        print()
        print("Remembered Relationships")
        print("------------------------")

        for item in result.remember_relationships:
            print(item.text)

    if result.unknown_files:
        print()
        print("Unknown files")
        print("-------------")

        for path in result.unknown_files:
            print(path)

    print()
    print("Library")
    print("-------")

    if result.library.oldest_timestamp is not None:
        oldest = datetime.fromtimestamp(
            result.library.oldest_timestamp,
            tz=timezone.utc,
        ).strftime("%d %b %Y")

        newest = datetime.fromtimestamp(
            result.library.newest_timestamp,
            tz=timezone.utc,
        ).strftime("%d %b %Y")

        print_stat("Oldest media", oldest)
        print_stat("Newest media", newest)

    if result.timeline:
        print()
        print("Timeline")
        print("--------")

        for year in sorted(result.timeline):
            print_stat(year, result.timeline[year])

        print()
        print_stat(
            "Largest year",
            f"{result.largest_year} "
            f"({result.largest_year_count:,} items)",
        )

    print()
    print("Recommendations")
    print("---------------")

    for recommendation in result.recommendations:
        print(recommendation)

    print()
    print("Migration Readiness")
    print("-------------------")

    for target in result.migration_targets:
        print_stat(target.name, target.status)

    failed_targets = [
        target for target in result.migration_targets
        if target.status != "Basic checks passed"
    ]

    if failed_targets:
        print()

        if result.missing_media:
            print(
                f"Reason: {result.missing_media:,} "
                "media JSON files do not have matching media"
            )

        if result.unknown_json:
            print(
                f"Reason: {result.unknown_json:,} "
                "unknown JSON files need investigation"
            )


def run_analyze(root_path):
    root = Path(root_path)
    result = AnalysisResult()

    files = [path for path in root.rglob("*") if path.is_file()]

    scan_files(root, files, result)

    if result.timeline:
        result.largest_year, result.largest_year_count = max(
            result.timeline.items(),
            key=lambda item: item[1],
        )

    basic_checks_passed = (
        result.missing_media == 0
        and result.unknown_json == 0
    )

    result.album_clean = 0
    result.album_partial = 0
    result.album_broken = 0

    for album in result.albums_found:
        album_status = get_album_integrity_status(album)

        if album_status == "Clean":
            result.album_clean += 1
        elif album_status == "Partial":
            result.album_partial += 1
        elif album_status == "Broken":
            result.album_broken += 1

    if not basic_checks_passed:
        migration_status = "Needs review"
    elif result.album_broken > 0:
        migration_status = "Needs review"
    elif result.album_partial > 0:
        migration_status = "Ready with limitations"
    else:
        migration_status = "Ready"

    result.migration_targets = [
        MigrationTarget("Immich", migration_status),
        MigrationTarget("PhotoPrism", migration_status),
        MigrationTarget("DigiKam", migration_status),
        MigrationTarget("Synology Photos", migration_status),
        MigrationTarget("Nextcloud Photos", migration_status),
    ]

    result.recommendations = build_recommendations(result)

    print_summary(root, result)
