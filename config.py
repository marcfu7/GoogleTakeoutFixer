from pathlib import Path

VERSION = "2.3.0-dev"

TAKEOUT = Path(r"D:\Takeout\Google Photos")
EXIFTOOL = Path(r"D:\Takeout\ExifTool\exiftool.exe")

MEDIA_EXTS = [".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif", ".mp4", ".mov", ".avi", ".mkv", ".3gp"]

KNOWN_NON_MEDIA_JSON = {"metadata.json", "remember-list.json"}
