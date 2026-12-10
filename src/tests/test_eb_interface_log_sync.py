import logging
import os
import time
from pathlib import Path

from utility_modules.eb_interface import _copy_session_logs_from_dir


def test_copy_session_logs_skips_files_older_than_session(tmp_path: Path) -> None:
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    source.mkdir()
    session_started_at = time.time()

    old_log = source / "RS422if_previous.log"
    old_log.write_text("previous run", encoding="utf-8")
    os.utime(old_log, (session_started_at - 60, session_started_at - 60))

    current_log = source / "RS422if_current.log"
    current_log.write_text("current run", encoding="utf-8")

    copied = _copy_session_logs_from_dir(
        source,
        destination,
        baseline_files=set(),
        logger=logging.getLogger(__name__),
        modified_after=session_started_at,
    )

    assert copied == 1
    assert not (destination / old_log.name).exists()
    assert (destination / current_log.name).read_text(encoding="utf-8") == "current run"
