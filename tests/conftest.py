import pytest

from collections.abc import Callable
from pathlib import Path

from brute.config import BruteSettings, load_settings, CONFIG_DIR_NAME, CONFIG_FILENAME
from brute.logging import Loggable
from brute.logging import NativeLogger, StdErrLogger


@pytest.fixture
def default_raw_settings():
    return {
        "Prompts": {
            "system": "You are a coding agent running in the user's terminal.\nYou can list files, read files, write files, and run shell commands.\nUse your tools to complete the user's task, then briefly summarize what you did.\nThe working directory is the folder the user launched you from.\n"
        },
        "Local_Models": {
            "list": [
                "Llama-3.2-3B-Instruct-8bit",
                "Qwen2.5-Coder-7B-Instruct-MLX-8bit",
                "Qwen3.5-9B-MLX-8bit",
                "Qwen3.8-27B-8bit"
            ],
            "default": "Qwen3.5-9B-MLX-8bit"
        },
        "Logging": {
            "level": "debug"
        },
        "MCP": {
            "mcp_server_config": "mcp_servers.json"
        },
        "Model_Client": {
            "base_url": "http://127.0.0.1:8000/v1"
        },
        "Secrets": {
            "default_key_path": "API/oMLX/api_key",
            "default_key_env_var": "OMLX_API_KEY",
            "default_subproc_command": [
                "gopass",
                "show",
                "-o"
            ]
        }
    }


@pytest.fixture
def settings(default_raw_settings) -> BruteSettings:
    return load_settings(default_raw_settings)


@pytest.fixture()
def stderr_logger() -> Loggable:
    """
    Create and return a logger that dumps to STDERR.
    """
    return StdErrLogger()


@pytest.fixture()
def native_logger(settings) -> Loggable:
    """
    Create and return a NativeLogger.
    """
    return NativeLogger(settings)


@pytest.fixture
def brute_config_dir() -> Path:
    current_dir = Path(__file__).resolve().parent
    project_root_dir = current_dir.parent
    brute_config_dir = project_root_dir / CONFIG_DIR_NAME

    if not brute_config_dir.exists():
        raise FileNotFoundError(f"brute config folder '{CONFIG_DIR_NAME}' not found.")

    return brute_config_dir


@pytest.fixture
def brute_config_path(brute_config_dir) -> Path:
    brute_config_path = brute_config_dir / CONFIG_FILENAME

    if not brute_config_path.exists():
        raise FileNotFoundError(f"brute config file '{CONFIG_FILENAME}' not found.")

    return brute_config_path
