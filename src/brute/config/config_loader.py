import brute.config.brute_settings as bs

def load_settings(raw_settings) -> bs.BruteSettings:
    system_prompt: str = raw_settings["Prompts"]["system"]
    prompts = bs.PromptsSetting(system=system_prompt)

    model_list: list[str] = raw_settings["Local_Models"]["list"]
    default: str = raw_settings["Local_Models"]["default"]
    local_models = bs.LocalModelsSetting(list=model_list, default=default)

    log_level: str = raw_settings["Logging"]["level"]
    logging = bs.LoggingSetting(level=log_level)

    mcp_svr_cfg: str = raw_settings["MCP"]["mcp_server_config"]
    mcp = bs.McpSetting(mcp_server_config=mcp_svr_cfg)

    base_url: str = raw_settings["Model_Client"]["base_url"]
    model_client = bs.ModelClientSetting(base_url=base_url)

    default_key_path = raw_settings["Secrets"]["default_key_path"]
    default_key_env_var = raw_settings["Secrets"]["default_key_env_var"]
    default_subproc_command = raw_settings["Secrets"]["default_subproc_command"]
    secrets = bs.SecretsSetting(
        default_key_path=default_key_path,
        default_key_env_var=default_key_env_var,
        default_subproc_command=default_subproc_command,
    )

    brute_settings = bs.BruteSettings(
        prompts=prompts,
        local_models=local_models,
        logging=logging,
        mcp=mcp,
        model_client=model_client,
        secrets=secrets,
    )

    return brute_settings
