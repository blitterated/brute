import pytest
import re
import tomllib

from collections.abc import Callable
from pathlib import Path


CONFIG_DIR_NAME = "config"
BRUTE_CONFIG_FILENAME = "brute.toml"


@pytest.fixture
def config_dir() -> Path:
    current_dir = Path(__file__).resolve().parent
    project_root_dir = current_dir.parent
    config_dir = project_root_dir / CONFIG_DIR_NAME

    print(f"current_dir: {current_dir}") # DEBUG
    print(f"project_root_dir: {project_root_dir}") # DEBUG
    print(f"config_dir: {config_dir}") # DEBUG

    if not config_dir.exists():
        raise FileNotFoundError(f"brute config folder '{CONFIG_DIR_NAME}' not found.")

    return config_dir


@pytest.fixture
def brute_config(config_dir) -> Path:
    brute_config = config_dir / BRUTE_CONFIG_FILENAME

    print(f"brute_config: {brute_config}") # DEBUG

    if not brute_config.exists():
        raise FileNotFoundError(f"brute config file '{BRUTE_CONFIG_FILENAME}' not found.")

    return brute_config


def test_load_configuration(brute_config):
    assert brute_config.exists()
