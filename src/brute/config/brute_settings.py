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
