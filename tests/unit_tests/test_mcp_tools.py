import sys # DEBUG

import asyncio
import pytest

from collections.abc import Callable
from contextlib import AsyncExitStack
from logging import Logger
from mcp import ClientSession, StdioServerParameters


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

        debug_msg = f"test_mcp_stack(): mcp_srvr_cfgs: >=>{mcp_srvr_cfgs}<=<" # DEBUG
        print(debug_msg, file=sys.stderr) # DEBUG
        brute_logger.debug(debug_msg) # DEBUG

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

        debug_msg = f"test_mcp_stack_multiple_calls(): found_reverse_response: {found_reverse_response}" # DEBUG
        print(debug_msg, file=sys.stderr) # DEBUG
        brute_logger.debug(debug_msg) # DEBUG

        debug_msg = f"test_mcp_stack_multiple_calls(): found_rot13_response:   {found_rot13_response}" # DEBUG
        print(debug_msg, file=sys.stderr) # DEBUG
        brute_logger.debug(debug_msg) # DEBUG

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
