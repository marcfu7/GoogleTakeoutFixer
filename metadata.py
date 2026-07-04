import subprocess
from types import SimpleNamespace

from config import EXIFTOOL
from utils import remove_exiftool_temp, rename_fake_webp


class ExifToolSession:
    def __init__(self):
        self.process = None

    def start(self):
        if self.process:
            return

        self.process = subprocess.Popen(
            [
                str(EXIFTOOL),
                "-stay_open",
                "True",
                "-@",
                "-",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def execute(self, args):
        self.start()

        for arg in args:
            self.process.stdin.write(f"{arg}\n")

        self.process.stdin.write("-execute\n")
        self.process.stdin.flush()

        output_lines = []

        while True:
            line = self.process.stdout.readline()

            if line.strip() == "{ready}":
                break

            output_lines.append(line)

        output = "".join(output_lines)

        return SimpleNamespace(
            returncode=0,
            stdout=output,
            stderr="",
        )

    def read_all_times(self, media):
        return self.execute(
            [
                "-a",
                "-G1",
                "-time:all",
                str(media),
            ]
        )

    def write_dates(self, media, date):
        media, _ = rename_fake_webp(media)
        remove_exiftool_temp(media)

        return self.execute(
            [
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
        )

    def close(self):
        if not self.process:
            return

        try:
            if self.process.stdin and not self.process.stdin.closed:
                self.process.stdin.write("-stay_open\n")
                self.process.stdin.write("False\n")
                self.process.stdin.flush()

            self.process.wait(timeout=10)

        except Exception:
            try:
                self.process.kill()
            except Exception:
                pass

        finally:
            self.process = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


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
    output = f"{result.stdout}\n{result.stderr}".lower()

    failed = (
        "error" in output
        or "0 image files updated" in output
        or "0 files updated" in output
        or "weren't updated" in output
    )

    return not failed, output.strip()