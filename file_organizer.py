"""
File Organizer Module
Moves files from a source directory into categorized folders.
"""

import os
import shutil
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

FILE_TYPES = {
    "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Videos": [".mp4", ".mkv", ".mov"],
    "Music": [".mp3", ".wav"],
    "Archives": [".zip", ".rar", ".tar", ".gz"],
    "Scripts": [".py", ".js", ".sh"],
}


def organize_downloads(source_dir: str, target_dir: str = None, dry_run: bool = False) -> dict:
    """
    Organize files in source_dir into categorized folders inside target_dir.
    If target_dir is None → it organizes in place.
    """
    src_path = Path(source_dir)
    if target_dir:
        tgt_path = Path(target_dir)
    else:
        tgt_path = src_path

    if not src_path.exists():
        raise FileNotFoundError(f"Source folder {src_path} does not exist")

    counts = {"moved": 0, "skipped": 0}

    for file in src_path.iterdir():
        if file.is_file():
            ext = file.suffix.lower()
            category = None
            for folder, extensions in FILE_TYPES.items():
                if ext in extensions:
                    category = folder
                    break
            if not category:
                category = "Misc"

            dest_folder = tgt_path / category
            dest_folder.mkdir(parents=True, exist_ok=True)

            dest_file = dest_folder / file.name

            if dry_run:
                logging.info(f"[DRY RUN] Would move {file} -> {dest_file}")
                counts["skipped"] += 1
            else:
                shutil.move(str(file), str(dest_file))
                logging.info(f"Moved {file} -> {dest_file}")
                counts["moved"] += 1

    return counts
