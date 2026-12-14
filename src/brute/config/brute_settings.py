from dataclasses import dataclass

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
