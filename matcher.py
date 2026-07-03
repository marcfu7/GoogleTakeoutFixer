from pathlib import Path

from config import MEDIA_EXTS
from utils import rename_fake_webp


def media_from_json_filename(json_path):
    name = json_path.name
    lower = name.lower()

    for ext in MEDIA_EXTS:
        marker = ext + "."
        idx = lower.find(marker)

        if idx != -1:
            base_name = name[:idx]
            media_name = name[:idx + len(ext)]

            # Normal case:
            # photo.jpg.supplemental.json -> photo.jpg
            normal_media = json_path.parent / media_name

            # Duplicate case:
            # video.mp4.supplemen(1).json -> video(1).mp4
            after_ext = name[idx + len(ext):]
            duplicate_media = None

            if "(1)" in after_ext:
                duplicate_media = json_path.parent / f"{base_name}(1){ext}"

            if duplicate_media and duplicate_media.exists():
                return duplicate_media

            return normal_media

    return None


def possible_title_variants(title):
    variants = []
    if not title:
        return variants

    p = Path(title)
    variants.append(p)

    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]:
        variants.append(Path(str(p)[:-len(p.suffix)]))

    stem = p.stem
    suffix = p.suffix

    if stem.endswith("_0"):
        variants.append(Path(stem[:-2] + suffix))

    if "_0." in title:
        variants.append(Path(title.replace("_0.", "_.")))

    return variants


def expand_candidate(c):
    out = [c]
    if c.suffix.lower() == ".webp":
        out.extend([c.with_suffix(".jpg"), c.with_suffix(".jpeg"), c.with_suffix(".png")])
    if c.suffix.lower() in [".jpg", ".jpeg", ".png"]:
        out.append(c.with_suffix(".webp"))
    return out


def find_media(json_path, data, dry_run=False):
    candidates = []

    from_name = media_from_json_filename(json_path)
    if from_name:
        candidates.append(from_name)

    title = data.get("title")
    for variant in possible_title_variants(title):
        candidates.append(json_path.parent / variant)

    for ext in MEDIA_EXTS:
        candidates.append(json_path.parent / (json_path.stem + ext))
        candidates.append(json_path.parent / (json_path.stem + "_" + ext))

    expanded = []
    for c in candidates:
        expanded.extend(expand_candidate(Path(c)))

    seen = set()
    for c in expanded:
        if c in seen:
            continue
        seen.add(c)

        if c.exists():
            return rename_fake_webp(c, dry_run=dry_run)

    return None, False
