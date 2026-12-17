import logging
import pytest

import brute.logging as brute_logging

from brute.config import BruteSettings


@pytest.fixture
def native_logger(settings: BruteSettings) -> brute_logging.NativeLogger:
    return brute_logging.NativeLogger(settings)


# caplog is the builtin Pytest fixture used to manipulate and configure Python logging.
# native_logger is a custom Pytest fixture that allows us to log with Python logging through NativeLogger.
# Together, they allow us to experiment with Python logging in Pytest.
def test_native_logger(caplog, native_logger, settings):
    # Default settings are loaded via the `settings` fixture in the root conftest.py.
    # That fixture uses the `default_raw_settings` fixture in the same file.
    # Those settings include logging level and root logger name.
    # This `with` block is extra insurance that we're using the log level and logger we expect.
    with caplog.at_level(logging.DEBUG):
        native_logger.debug("DEBUG level log message")
        native_logger.info("INFO level log message")
        native_logger.warning("WARNING level log message")
        native_logger.error("ERROR level log message")
        native_logger.critical("CRITICAL level log message")

        assert(len([r for r in caplog.records if r.levelname == "DEBUG"]) == 1)
        assert(len([r for r in caplog.records if r.levelname == "INFO"]) == 1)
        assert(len([r for r in caplog.records if r.levelname == "WARNING"]) == 1)
        assert(len([r for r in caplog.records if r.levelname == "ERROR"]) == 1)
        assert(len([r for r in caplog.records if r.levelname == "CRITICAL"]) == 1)
