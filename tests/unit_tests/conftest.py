import json
import pytest

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Unpack

from brute.logging import StdErrLogger


@dataclass
class ExpectedFile:
    path:       str
    name:       str
    full_path:  str
    content:    str


@pytest.fixture()
def stderr_logger() -> StdErrLogger:
    return StdErrLogger()


@pytest.fixture()
def generate_expected_file(tmp_path: Path) -> Callable[[str, str, bool], ExpectedFile]:
    """Return a factory function for creating test files for model tools."""
    def generate(file_name: str, file_content: str, create: bool = True):
        """Create metadata for a test file, optionally create the file, and return the metadata in an ExpectedFile."""
        test_file = tmp_path / file_name

        if (create):
            test_file.write_text(file_content, encoding="utf-8")

        return ExpectedFile(path=str(tmp_path),
                            name=file_name,
                            full_path=str(test_file),
                            content=file_content)

    return generate


@pytest.fixture()
def generate_expected_markdown_file(
    generate_expected_file: Callable[[str, str, bool], ExpectedFile]
) -> Callable[[str, bool], ExpectedFile]:
    """Return a factory function for creating test files for model tools."""
    def generate(file_name: str, create: bool = True):
        """Create metadata for a markdown test file, optionally create the file, and return the metadata in an ExpectedFile."""
        file_content = f"I\nam\na\nhappy\nlittle\n{file_name}"
        return generate_expected_file(file_name, file_content, create)

    return generate


@pytest.fixture()
def createMcpTestConfigFile(tmp_path: Path) -> Callable[[dict], Path]:
    """
    Generate and return a temp mcpServers.json file for testing purposes.
    """
    def generate(mcp_cfg: dict) -> Path:
        mcp_cfg_content = json.dumps(mcp_cfg)
        mcp_test_cfg_file = tmp_path / "mcpServers.json"
        mcp_test_cfg_file.write_text(mcp_cfg_content, encoding="utf-8")
        return mcp_test_cfg_file
    return generate


def generateMcpTestConfig(*mcp_server_names: str) -> dict:
    """
    Create config for an mcpServers.json config file.

    All servers will point to an instance of stdio_mcp_test_server.py.
    """
    mcpServerConfigs: dict = { "mcpServers": {} }

    for mcp in mcp_server_names:
        mcpServerConfigs["mcpServers"][mcp] = {
            "command": "uv",
            "args": [ "run", "tests/unit_tests/stdio_mcp_test_server.py" ],
            #"args": [ "run", "tests/unit_tests/broken_stdio_mcp_test_server.py" ],
        }

    return mcpServerConfigs


@pytest.fixture()
def generateMcpTestConfigFile(
    createMcpTestConfigFile: Callable[[str], Path]
) -> Callable[[str], Path]:
    """
    Generate and return an mcpServers.json file for testing purposes.

    Each server entry will use one of the routing_names passed in, and
    each will also point to an instance of stdio_mcp_test_server.py.
    """
    def generate(*mcp_server_names: str) -> Path:
        mcp_test_cfg_content = generateMcpTestConfig(*mcp_server_names)
        return createMcpTestConfigFile(mcp_test_cfg_content)
    return generate
