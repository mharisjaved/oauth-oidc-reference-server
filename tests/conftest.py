"""Skips the live tests in tests/compliance unless TARGET names the server to call."""
import os
from pathlib import Path

import pytest

COMPLIANCE = Path(__file__).parent / "compliance"
REASON = "live tests need a running server: TARGET=PYTHON uv run pytest tests/compliance"
# Read here, before a live test file loads .env: a TARGET in that file comes too late to start them.
TARGET = os.getenv("TARGET")


def pytest_collection_modifyitems(items):
    for item in items:
        if not TARGET and COMPLIANCE in item.path.parents:
            item.add_marker(pytest.mark.skip(reason=REASON))


def pytest_terminal_summary(terminalreporter):
    # Without -rs, pytest counts skipped tests but does not say why.
    if any(REASON in str(report.longrepr) for report in terminalreporter.stats.get("skipped", [])):
        terminalreporter.write_line(f"Skipped: {REASON}")
