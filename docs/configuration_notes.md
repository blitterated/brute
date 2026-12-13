# Weaving in better configuration

Early experimentation has left behind too many hard coded settings. It's time to collect those into a centralized, passable reference.


## Locations of Settings

| Setting                 | Description                                         | File                                  | Line    | Value                              |
| ----------------------- | --------------------------------------------------- | ------------------------------------- | ------- | ---------------------------------- |
| MODEL                   | The active AI model.                                | `src/brute/__init__.py`               | 4-7     | Various model names.               |
| SYSTEM_PROMPT           | The invariant system prompt.                        | `src/brute/__init__.py`               | 10-15   | System prompt text.                |
| LOG                     | Logging.                                            | `src/brute/brute.py`                  | 18      | The actual logger instance.        |
| mcp_cfg_path            | The path to `mcp_servers.json`.                     | `src/brute/brute.py`                  | 103     | `mcp_servers.json` path.           |
| base_url                | URL to the inference engine's API.                  | `src/brute/model_client/client.py`    | 8, 16   | `http://127.0.0.1:8000/v1`         |
| api_key                 | The API key for accessing inference.                | `src/brute/model_client/client.py`    | 9, 17   | `src/brute/model_client/client.py` |
| DEFAULT_KEY_PATH        | Gopass path for API key.                            | `src/brute/secrets/api_key.py`        | 7       | `API/oMLX/api_key`                 |
| DEFAULT_KEY_ENV_VAR     | Name of optional env var holding Gopass path to key | `src/brute/secrets/api_key.py`        | 8       | `OMLX_API_KEY`                     |
| DEFAULT_SUBPROC_COMMAND | Command array for accessing Gopass                  | `src/brute/secrets/api_key.py`        | 10      | `["gopass", "show", "-o"]`         |
