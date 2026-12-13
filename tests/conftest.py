import pytest

from pathlib import Path

from brute.logging import Loggable
from brute.logging import StdErrLogger


@pytest.fixture()
def stderr_logger() -> Loggable:
    """
    Create and return a logger that dumps to STDERR.
    """
    return StdErrLogger()
