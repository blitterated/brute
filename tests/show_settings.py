import pytest
import json
import logging
import tomllib

from pathlib import Path

import brute.config as config
from brute.logging.brute_logging import (
    DEFAULT_LOGGING_CONFIG,
    configure_logging,
)


SEP = '-' * 60


# Make any function a test, regardless of its name
def make_test(func):
    func.__test__ = True
    return func


# Run all exploratory tests with the following:
# uv run -m pytest -m exploratory tests/show_settings.py

# uv run -m pytest tests/show_settings.py::dump_default_raw_settings
@make_test
@pytest.mark.exploratory
def dump_default_raw_settings(default_raw_settings):
    pretty_raw_settings = json.dumps(default_raw_settings, indent=4)
    print(f"\n\nDefault Raw Settings:\n{SEP}\n\n{pretty_raw_settings}")


# uv run -m pytest tests/show_settings.py::dump_brute_config
@make_test
@pytest.mark.exploratory
def dump_brute_config(brute_config_path):
    with open(brute_config_path, "rb") as bcfg:
        raw_config = tomllib.load(bcfg)
    pretty_brute_config = json.dumps(raw_config, indent=4)
    print(f"\n\nBrute Config Settings:\n{SEP}\n\n{pretty_brute_config}")


# uv run -m pytest tests/show_settings.py::dump_brute_logging_config
@make_test
@pytest.mark.exploratory
def dump_brute_logging_config():
    pretty_brute_logging_config = json.dumps(DEFAULT_LOGGING_CONFIG, indent=4)
    print(f"\n\nBrute Logging Settings:\n{SEP}\n\n{pretty_brute_logging_config}")


# uv run -m pytest tests/show_settings.py::dump_configured_loggers
@make_test
@pytest.mark.exploratory
def dump_configured_loggers():
    configure_logging(),
    loggers = [name for name in logging.root.manager.loggerDict]
    pretty_logger_list = "\n\t".join(loggers)
    print(f"\n\nCurrent Loggers:\n{SEP}\n\t{pretty_logger_list}")
