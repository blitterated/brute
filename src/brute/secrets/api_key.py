import os
import subprocess

from dataclasses import dataclass

from brute.config import BruteSettings


@dataclass
class KeyResult:
    success: bool = False
    api_key: str  = ""


def _get_key_from_env(settings: BruteSettings):
    api_key = os.getenv(settings.secrets.default_key_env_var)

    if (api_key == None):
        return KeyResult(success=False)
    else:
        return KeyResult(success=True, api_key=api_key)


def _get_key_from_gopass(settings: BruteSettings) -> str:
    subproc_cmd: list[str] = [*settings.secrets.default_subproc_command]
    subproc_cmd.append(settings.secrets.default_key_path)

    try:
        result = subprocess.run(
            subproc_cmd,
            capture_output=True,
            text=True,
            check=True
        )
        api_key = result.stdout.strip()

        return api_key

    except subprocess.CalledProcessError as ex:
        raise RuntimeError(f"gopass failed for '{settings.secrets.default_key_path}': {ex.stderr.strip()}") from ex


def get_key(settings: BruteSettings) -> str:
    key_result = _get_key_from_env(settings)
    if (key_result.success):
        return key_result.api_key

    return _get_key_from_gopass(settings)
