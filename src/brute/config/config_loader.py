import sys # DEBUG

import json
import tomllib

from pathlib import Path

from .brute_settings import (
    BruteSettings,
    LocalModelsSetting,
    LoggingSetting,
    McpSetting,
    ModelClientSetting,
    PromptsSetting,
    SecretsSetting,
)

from .config_path_constants import CONFIG_DIR_NAME, CONFIG_FILENAME


def load_settings(raw_settings: dict) -> BruteSettings:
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


def _locate_project_root_folder() -> Path:
    current_folder = Path(__file__).resolve().parent
    while current_folder != current_folder.parent:
        if (current_folder / "pyproject.toml").exists():
            return current_folder
        current_folder = current_folder.parent
    raise FileNotFoundError("project root not found.")


def load_settings_from_config_file() -> BruteSettings:
    project_root_path = _locate_project_root_folder()
    brute_config_path = project_root_path / CONFIG_DIR_NAME / CONFIG_FILENAME
    with open(brute_config_path, "rb") as bcfg:
        raw_config = tomllib.load(bcfg)
    settings = load_settings(raw_config)
    return settings


# TODO: Delete this code once MCP is passing and working again.
#def load_mcp_server_config_settings(mcp_cfg_json: str) -> dict:
#    mcp_cfgs: dict      = json.loads(mcp_cfg_json)
#    mcp_srvr_cfgs: dict = mcp_cfgs["mcpServers"]
#    return mcp_srvr_cfgs


def load_mcp_server_config_settings_from_file(settings: BruteSettings) -> dict:
    project_root: Path  = _locate_project_root_folder()
    mcp_cfg_path: Path  = project_root / CONFIG_DIR_NAME / settings.mcp.mcp_server_config
    mcp_cfg_json: str   = mcp_cfg_path.read_text(encoding="utf-8")
    mcp_srvr_cfgs: dict = json.loads(mcp_cfg_json)

    print(f"config_loader: load_mcp_server_config_settings_from_file(): mcp_srvr_cfgs: >=>{mcp_srvr_cfgs}<=<", file=sys.stderr) # DEBUG

    return mcp_srvr_cfgs
