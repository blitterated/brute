import os
import pytest
import random
import re

from collections.abc import Callable

import brute.secrets.api_key as api_key
import brute.config.brute_settings as bsettings


TEST_KEY_PATH = "API/oMLX/api_key"
TEST_KEY_ENV_VAR = "OMLX_API_KEY"
TEST_SUBPROC_COMMAND = ["gopass", "show", "-o"]

# Occassionally, intermittently, the test suite gets run in the same terminal where the api key
# envronment variable has been set. This fixture prevents tests which depend on it *NOT* being
# set from failing.
@pytest.fixture
def hide_api_key_env_var():
    """
    Prevents tests from failing if the API key env var is set.

    Look at TEST_KEY_ENV_VAR for the name of the API key env var.
    """
    # Value is either the env var's or None.
    api_key = os.getenv(TEST_KEY_ENV_VAR)

    if (api_key):
        # Setup: Remove the env var from the process' environment.
        os.environ.pop(TEST_KEY_ENV_VAR)

        # Run the test.
        yield

        # Teardown: Restore the env var to the environment.
        os.environ[TEST_KEY_ENV_VAR] = api_key

    else:
        # Just run the test. No setup or teardown necessary.
        yield


class SecretsSettingStub():
    def __init__(
        self,
        default_key_path: str,
        default_key_env_var: str,
        default_subproc_command: list[str],
    ):
        self._default_key_path        = default_key_path
        self._default_key_env_var     = default_key_env_var
        self._default_subproc_command = default_subproc_command

    @property
    def default_key_path(self) -> str:
        return self._default_key_path
    @property
    def default_key_env_var(self) -> str:
        return self._default_key_env_var
    @property
    def default_subproc_command(self) -> list[str]:
        return self._default_subproc_command


class BruteSettingsStub():
    def __init__(self, secrets_stub: SecretsSettingStub):
        self._secrets = secrets_stub

    @property
    def prompts(self) -> bsettings.PromptsSetting:
        raise RuntimeError(f"BruteSettingsStub.prompts was called")
    @property
    def local_models(self) -> bsettings.LocalModelsSetting:
        raise RuntimeError(f"BruteSettingsStub.local_models was called")
    @property
    def logging(self) -> bsettings.LoggingSetting:
        raise RuntimeError(f"BruteSettingsStub.logging was called")
    @property
    def mcp(self) -> bsettings.McpSetting:
        raise RuntimeError(f"BruteSettingsStub.mcp was called")
    @property
    def model_client(self) -> bsettings.ModelClientSetting:
        raise RuntimeError(f"BruteSettingsStub.model_client was called")
    @property
    def secrets(self) -> SecretsSettingStub:
        return self._secrets


@pytest.fixture
def make_brute_settings_stub() -> Callable[[str, str, str], BruteSettingsStub]:
    def generate(
        default_key_path: str,
        default_key_env_var: str,
        default_subproc_command: str,
    ):
        secrets_stub = SecretsSettingStub(default_key_path, default_key_env_var, default_subproc_command)
        settings_stub = BruteSettingsStub(secrets_stub)
        return settings_stub

    return generate


def test_get_key_from_env(monkeypatch, make_brute_settings_stub):
    # Arrange
#    rnd_env_var_name = f"{settings_stub.secrets.default_key_env_var}_{''.join(random.choices('0123456789ABCDEF', k=16))}"
    rnd_env_var_name = f"{TEST_KEY_ENV_VAR}_{''.join(random.choices('0123456789ABCDEF', k=16))}"
    expected_secret = "password123"

    # Arrange: use the randomized env var name
#    monkeypatch.setattr(api_key, 'DEFAULT_KEY_ENV_VAR', rnd_env_var_name)
    settings_stub = make_brute_settings_stub(
        default_key_path=TEST_KEY_PATH,
        default_key_env_var=rnd_env_var_name,
        default_subproc_command=TEST_SUBPROC_COMMAND,
    )

    # Arrange: Write out the test value.
    os.environ[rnd_env_var_name] = expected_secret

    # Act
    found_secret = api_key.get_key(settings_stub)

    # Assert
    assert(found_secret == expected_secret)

    # Teardown the env var
    del os.environ[rnd_env_var_name]


def test_get_key_with_subproc_command(monkeypatch, hide_api_key_env_var, make_brute_settings_stub):
    # Arrange
    expected_secret = "password123"

    test_key = "api/give/secrets/now"

    # Just regurgitate the expected_secret from the shell.
    # The default subproc command calls out to gopass
    test_subproc_command = ['python3', '-c', 'import sys; print(sys.argv[1])', expected_secret]

#    monkeypatch.setattr(api_key, 'DEFAULT_KEY_PATH', test_key)
#    monkeypatch.setattr(api_key, 'DEFAULT_SUBPROC_COMMAND', test_subproc_command)
    settings_stub = make_brute_settings_stub(
        default_key_path=test_key,
        default_key_env_var=TEST_KEY_ENV_VAR,
        default_subproc_command=test_subproc_command,
    )

    # Act
    found_secret = api_key.get_key(settings_stub)

    # Assert
    assert found_secret == expected_secret


def test_get_key_throws_ex_with_bad_key(monkeypatch, hide_api_key_env_var, make_brute_settings_stub):
    bad_key = "/i/am/a/bad/key"
    expected_msg = f"gopass failed for '{bad_key}'"

#    monkeypatch.setattr(api_key, 'DEFAULT_KEY_PATH', bad_key)
    settings_stub = make_brute_settings_stub(
        default_key_path=bad_key,
        default_key_env_var=TEST_KEY_ENV_VAR,
        default_subproc_command=TEST_SUBPROC_COMMAND,
    )

    with pytest.raises(RuntimeError, match=re.escape(expected_msg)):
        api_key.get_key(settings_stub)
