from datetime import datetime
from pathlib import Path

from config import VERSION


def create_log_file(total, takeout, exiftool):
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    log_path = logs_dir / (
        f"TakeoutFix_v{VERSION.replace('.', '_').replace('-', '_')}_{timestamp}.log"
    )

    log = log_path.open("w", encoding="utf-8")

    log.write(f"Google Takeout Fixer v{VERSION}\n")
    log.write("=" * 36 + "\n")
    log.write(f"Run started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    log.write(f"Takeout folder: {takeout}\n")
    log.write(f"ExifTool: {exiftool}\n")
    log.write(f"JSON files: {total}\n\n")

    return log_path, log