import json
import pytest
import re
import tomllib

from collections.abc import Callable
from dataclasses import dataclass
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

@dataclass()
class PromptsSetting:
    system: str

@dataclass()
class LocalModelsSetting:
    list: list[str]
    default: str

@dataclass()
class LoggingSetting:
    level: str

@dataclass()
class McpSetting:
    mcp_server_config: str

@dataclass()
class ModelClientSetting:
    base_url: str

@dataclass()
class SecretsSetting:
    default_key_path: str
    default_key_env_var: str
    default_subproc_command: list[str]


@dataclass()
class BruteSettings():
    prompts: PromptsSetting
    local_models: LocalModelsSetting
    logging: LoggingSetting
    mcp: McpSetting
    model_client: ModelClientSetting
    secrets: SecretsSetting


def load_settings(raw_settings) -> BruteSettings:
    system_prompt: str = raw_settings["Prompts"]["system"]
    prompts = PromptsSetting(system=system_prompt)

    model_list: list[str] = raw_settings["Local_Models"]["list"]
    default: str = raw_settings["Local_Models"]["default"]
    local_models = LocalModelsSetting(list=model_list, default=default)

    log_level: str = raw_settings["Logging"]["level"]
    logging = LoggingSetting(level=log_level)

    mcp_svr_cfg: str = raw_settings["MCP"]["mcp_server_config"]
    mcp = McpSetting(mcp_server_config=mcp_svr_cfg)

    base_url: str = raw_settings["Model_Client"]["base_url"]
    model_client = ModelClientSetting(base_url=base_url)

    default_key_path = raw_settings["Secrets"]["default_key_path"]
    default_key_env_var = raw_settings["Secrets"]["default_key_env_var"]
    default_subproc_command = raw_settings["Secrets"]["default_subproc_command"]
    secrets = SecretsSetting(
        default_key_path=default_key_path,
        default_key_env_var=default_key_env_var,
        default_subproc_command=default_subproc_command,
    )

    brute_settings = BruteSettings(
        prompts=prompts,
        local_models=local_models,
        logging=logging,
        mcp=mcp,
        model_client=model_client,
        secrets=secrets,
    )

    return brute_settings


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
    settings = load_settings(default_raw_settings)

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


def test_load_configuration_file(brute_config):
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
