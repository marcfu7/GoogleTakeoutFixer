from config import EXIFTOOL
from utils import exiftool_with_retry, remove_exiftool_temp, rename_fake_webp


class ExifToolSession:
    def read_all_times(self, media):
        args = [
            str(EXIFTOOL),
            "-a",
            "-G1",
            "-time:all",
            str(media),
        ]

        return exiftool_with_retry(args)

    def write_dates(self, media, date):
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

        return exiftool_with_retry(args)


def already_correct(media, date, session=None):
    session = session or ExifToolSession()

    result = session.read_all_times(media)

    if result.returncode != 0:
        return False

    text = result.stdout

    has_target_date = date in text
    has_file_modified = "File Modification Date/Time" in text and date in text

    return has_target_date and has_file_modified


def write_dates(media, date, session=None):
    session = session or ExifToolSession()

    result = session.write_dates(media, date)

    return result.returncode == 0, result.stderr.strip()