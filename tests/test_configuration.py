import pytest
import re
import tomllib

import brute.config as config


def test_load_settings(default_raw_settings):
    # Arrange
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
    settings = config.load_settings(default_raw_settings)

    # Assert
    assert(settings.prompts.system) # <== Not None or Empty.
    for m in expected_local_models:
        assert m in settings.local_models.list
    assert(settings.local_models.default == expected_default_model)
    assert(settings.logging.level == expected_log_level)
    assert(settings.mcp.mcp_server_config == expected_mcp_server_config)
    assert(settings.model_client.base_url == expected_base_url)
    assert(settings.secrets.default_key_path == expected_default_key_path)
    assert(settings.secrets.default_key_env_var == expected_default_key_env_var)
    assert(settings.secrets.default_subproc_command == expected_default_subproc_command)


def test_load_configuration_file(brute_config_path):
    # Arrange
    with open(brute_config_path, "rb") as bcfg:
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
    found_system_prompt           = brute_settings["Prompts"]["system"]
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

    # Acquire
    #sep = '-' * 60
    #pretty_config = json.dumps(brute_settings, indent=4)
    #print(f"brute Configuration:\n{sep}\n\n{pretty_config}")
