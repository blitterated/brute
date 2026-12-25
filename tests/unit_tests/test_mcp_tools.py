import asyncio
import logging
import pytest

from collections.abc import Callable
from contextlib import AsyncExitStack
from logging import Logger
from mcp import ClientSession, StdioServerParameters

from brute.logging import log_prep_json, BRUTE_LOGGER_NAME
from brute.logging.debug import stderr_print
from brute.tools import ToolManager
from brute.tools.mcp import McpServerManager

from .stdio_mcp_test_server import StdIoMcpTestServer


MCP_SERVER_NAME = "reverse"


@pytest.mark.asyncio
async def test_mcp_stack(
    generate_mcp_test_config: Callable[[str], dict],
    brute_logger: Logger
):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_arguments = { "aString": "Pack my box with five dozen liquor jugs!" }
        expected_mcp_tool_response = "!sguj rouqil nezod evif htiw xob ym kcaP"

        mcp_srvr_cfgs = generate_mcp_test_config(MCP_SERVER_NAME)

        brute_logger.debug(f"test_mcp_stack(): mcp_srvr_cfgs:{log_prep_json(mcp_srvr_cfgs)}")

        mcp_mgr = McpServerManager(stack, mcp_srvr_cfgs)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_mcp_tool_response = await tool_mgr.call(StdIoMcpTestServer.reverse_tool_name, tool_arguments)

        # Assert
        assert found_mcp_tool_response == expected_mcp_tool_response


@pytest.mark.asyncio
async def test_mcp_stack_multiple_calls(
    generate_mcp_test_config: Callable[[str], dict],
    brute_logger: Logger
):
    async with AsyncExitStack() as stack:
        # Arrange
        reverse_tool_arguments    = { "aString": "The five boxing wizards jump quickly." }
        expected_reverse_response = ".ylkciuq pmuj sdraziw gnixob evif ehT"
        expected_rot13_response   = ".lyxpvhd czhw fqenmvj tavkbo rivs ruG"

        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(MCP_SERVER_NAME))
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_reverse_response = await tool_mgr.call(StdIoMcpTestServer.reverse_tool_name, reverse_tool_arguments)
        rot13_tool_arguments   = { "aString": found_reverse_response }
        found_rot13_response   = await tool_mgr.call(StdIoMcpTestServer.rot13_tool_name, rot13_tool_arguments)

        brute_logger.debug(f"test_mcp_stack_multiple_calls(): found_reverse_response: {found_reverse_response}")
        brute_logger.debug(f"test_mcp_stack_multiple_calls(): found_rot13_response:   {found_rot13_response}")

        # Assert
        assert found_reverse_response == expected_reverse_response
        assert found_rot13_response   == expected_rot13_response


@pytest.mark.asyncio
async def test_tools_property(
    generate_mcp_test_config: Callable[[str], dict]
):
    async with AsyncExitStack() as stack:
        # Arrange
        expected_mcp_tools = [StdIoMcpTestServer.reverse_tool_name, StdIoMcpTestServer.rot13_tool_name]
        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(MCP_SERVER_NAME))
        await mcp_mgr.launch_servers()

        # Act
        found_mcp_tools = sorted([mcp.routing_name for mcp in mcp_mgr.tools])

        # Assert
        assert found_mcp_tools == expected_mcp_tools


# @pytest.fixture() tests/conftest.py::brute_logger()
#   brute_logging.py::get_brute_logger()
#     brute_logging.py::configure_logging()
#     brute_logging.py::configure_logging()
@pytest.mark.asyncio
async def test_empty_mcp_server_config_logs_warning(caplog):
    caplog.set_level(logging.DEBUG, logger=BRUTE_LOGGER_NAME)

    async with AsyncExitStack() as stack:
        # Arrange
        empty_mcp_server_config = {}
        expected_log_msg = "mcp_servers.json is empty."

        # Act
        mcp_mgr = McpServerManager(stack, empty_mcp_server_config)

        # Assert
        assert expected_log_msg in caplog.text


@pytest.mark.asyncio
async def test_mcp_server_config_missing_key_logs_warning(caplog):
    caplog.set_level(logging.DEBUG, logger=BRUTE_LOGGER_NAME)

    async with AsyncExitStack() as stack:
        # Arrange
        missing_key_config = { "foo": "bar", "baz": "qux" }
        expected_log_msg = "mcp_servers.json is missing the \"mcpServers\" key."

        # Act
        mcp_mgr = McpServerManager(stack, missing_key_config)

        # Assert
        assert expected_log_msg in caplog.text


@pytest.mark.asyncio
async def test_mcp_server_config_empty_mcpserver_key_logs_warning(caplog):
    caplog.set_level(logging.DEBUG, logger=BRUTE_LOGGER_NAME)

    async with AsyncExitStack() as stack:
        # Arrange
        empty_mcpservers_key_config = { "mcpServers": {} }
        expected_log_msg = "The \"mcpServers\" key in mcp_servers.json is empty."

        # Act
        mcp_mgr = McpServerManager(stack, empty_mcpservers_key_config)

        # Assert
        assert expected_log_msg in caplog.text
