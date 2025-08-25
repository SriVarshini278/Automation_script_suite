"""
Tests for file organizer module.
"""

import os
from pathlib import Path
from automation_suite import file_organizer


def test_pdf_goes_to_documents(tmp_path):
    """PDF file should be moved into a Documents folder."""
    src = tmp_path / "downloads"
    src.mkdir()
    f = src / "report.pdf"
    f.write_text("fake pdf data")

    result = file_organizer.organize_downloads(str(src))

    docs_dir = src / "Documents"
    assert (docs_dir / "report.pdf").exists()
    assert result["moved"] == 1


def test_unknown_file_goes_to_misc(tmp_path):
    """Unknown extensions should go into Misc folder."""
    src = tmp_path / "downloads"
    src.mkdir()
    f = src / "data.custom"
    f.write_text("weird data")

    result = file_organizer.organize_downloads(str(src))

    misc_dir = src / "Misc"
    assert (misc_dir / "data.custom").exists()
    assert result["moved"] == 1


def test_empty_downloads_folder(tmp_path):
    """Should not fail if downloads folder is empty."""
    src = tmp_path / "downloads"
    src.mkdir()

    result = file_organizer.organize_downloads(str(src))

    assert result["moved"] == 0
    assert result["skipped"] == 0


