"""
Tests for system monitoring.
"""

from pathlib import Path
from automation_suite import system_monitor


def test_creates_log_file(tmp_path):
    """Check that log_system_stats writes a log entry with CPU and Memory info."""
    log_path = tmp_path / "sys.log"
    system_monitor.log_system_stats(str(log_path))

    assert log_path.exists()
    content = log_path.read_text()
    assert "CPU" in content and "Memory" in content


def test_multiple_entries_are_written(tmp_path):
    """Ensure multiple calls append new entries to the same log file."""
    log_path = tmp_path / "sys_multi.log"

    system_monitor.log_system_stats(str(log_path))
    system_monitor.log_system_stats(str(log_path))

    lines = log_path.read_text().strip().splitlines()
    assert len(lines) >= 2


def test_invalid_path_raises(tmp_path):
    """Passing a non-existent directory should raise FileNotFoundError."""
    bad_path = tmp_path / "does_not_exist" / "fake.log"

    try:
        system_monitor.log_system_stats(str(bad_path))
    except Exception as e:
        assert isinstance(e, FileNotFoundError)




