import sys # DEBUG

import json
import pytest

from collections.abc import Callable
from dataclasses import dataclass
from logging import Logger
from pathlib import Path
from typing import Unpack


@dataclass
class ExpectedFile:
    path:       str
    name:       str
    full_path:  str
    content:    str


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
def generate_mcp_test_config(brute_logger: Logger) -> Callable[[str], dict]:
    """
    Create config for an mcpServers.json config file.

    All servers will point to an instance of stdio_mcp_test_server.py.
    """
    def generate(*mcp_server_names: str) -> dict:
        mcp_server_configs: dict = { "mcpServers": {} }

        for mcp in mcp_server_names:
            mcp_server_configs["mcpServers"][mcp] = {
                "command": "uv",
                "args": [ "run", "tests/unit_tests/stdio_mcp_test_server.py" ],
            }

        debug_msg = f"generate_mcp_test_config(): mcp_server_configs: >=>{mcp_server_configs}<=<" # DEBUG
        print(debug_msg, file=sys.stderr) # DEBUG
        brute_logger.debug(debug_msg) # DEBUG

        return mcp_server_configs
    return generate
