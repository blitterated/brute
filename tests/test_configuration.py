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
    # Arrange
    with open(brute_config, "rb") as bcfg:
        brute_settings = tomllib.load(bcfg)

    expected_local_models = [
        "Llama-3.2-3B-Instruct-8bit",
        "Qwen2.5-Coder-7B-Instruct-MLX-8bit",
        "Qwen3.5-9B-MLX-8bit",
        "Qwen3.8-27B-8bit"
    ]
    expected_default_model           = "Qwen3.5-9B-MLX-8bit"
    expected_log_level               = "debug"
    expected_mcp_server_config       = "mcp_servers.json"
    expected_base_url                = "http://127.0.0.1:8000/v1"
    expected_default_key_path        = "API/oMLX/api_key"
    expected_default_key_env_var     = "OMLX_API_KEY"
    expected_default_subproc_command = [ "gopass", "show", "-o" ]


    # Act
    found_system_prompt           = brute_settings["brute"]["system_prompt"]
    found_local_models            = brute_settings["Local_Models"]["list"]
    found_default_model           = brute_settings["Local_Models"]["default"]
    found_log_level               = brute_settings["Logging"]["level"]
    found_mcp_server_config       = brute_settings["MCP"]["mcp_server_config"]
    found_base_url                = brute_settings["Model_Client"]["base_url"]
    found_default_key_path        = brute_settings["Secrets"]["default_key_path"]
    found_default_key_env_var     = brute_settings["Secrets"]["default_key_env_var"]
    found_default_subproc_command = brute_settings["Secrets"]["default_subproc_command"]

    # Assert
    assert(found_system_prompt) # <== Not None or Empty.
    for m in expected_local_models:
        assert m in found_local_models
    assert(found_default_model == expected_default_model)
    assert(found_log_level == expected_log_level)
    assert(found_mcp_server_config == expected_mcp_server_config)
    assert(found_base_url == expected_base_url)
    assert(found_default_key_path == expected_default_key_path)
    assert(found_default_key_env_var == expected_default_key_env_var)
    assert(found_default_subproc_command == expected_default_subproc_command)
