from config import EXIFTOOL
from utils import exiftool_with_retry, remove_exiftool_temp, rename_fake_webp


def already_correct(media, date):
    args = [
        str(EXIFTOOL),
        "-a",
        "-G1",
        "-time:all",
        str(media),
    ]

    result = exiftool_with_retry(args)

    if result.returncode != 0:
        return False

    text = result.stdout

    has_target_date = date in text
    has_file_modified = "File Modification Date/Time" in text and date in text

    return has_target_date and has_file_modified


def write_dates(media, date):
    media, _ = rename_fake_webp(media)
    remove_exiftool_temp(media)

    args = [
        str(EXIFTOOL),
        f"-DateTimeOriginal={date}",
        f"-CreateDate={date}",
        f"-ModifyDate={date}",
        f"-QuickTime:CreateDate={date}",
        f"-QuickTime:ModifyDate={date}",
        f"-MediaCreateDate={date}",
        f"-MediaModifyDate={date}",
        f"-TrackCreateDate={date}",
        f"-TrackModifyDate={date}",
        f"-FileModifyDate={date}",
        f"-FileCreateDate={date}",
        "-overwrite_original",
        str(media),
    ]

    result = exiftool_with_retry(args)
    return result.returncode == 0, result.stderr.strip()
