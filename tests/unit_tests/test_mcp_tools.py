import sys # DEBUG

import asyncio
import json
import pytest
import re

from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from pathlib import Path

from brute.tools import ToolManager
from brute.tools.mcp import McpServerManager

from .stdio_mcp_test_server import StdIoMcpTestServer


MCP_SERVER_NAME = "reverse"


# brute_loops: launch_user_loop(): mcp_srvr_cfgs:
#
# {
#     'time': {'command': 'uvx', 'args': ['mcp-server-time']},
#     'fetch': {'command': 'uvx', 'args': ['mcp-server-fetch']},
#     'testbench': {'command': 'uvx', 'args': ['mcp-testbench', 'serve']}
# }
#
# test_mcp_stack(): mcp_test_cfg:
#
# {
#     'mcpServers': {
#         'reverse': {'command': 'uv', 'args': ['run', 'tests/unit_tests/stdio_mcp_test_server.py']}
#     }
# }
#
# generate_mcp_test_config(): mcp_server_configs:
#
# {
#     'mcpServers': {
#         'reverse': {'command': 'uv', 'args': ['run', 'tests/unit_tests/stdio_mcp_test_server.py']}
#      }
# }



@pytest.mark.asyncio
async def test_mcp_stack(generate_mcp_test_config, native_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_arguments = { "aString": "Pack my box with five dozen liquor jugs!" }
        expected_mcp_tool_response = "!sguj rouqil nezod evif htiw xob ym kcaP"

        mcp_srvr_cfgs = generate_mcp_test_config(MCP_SERVER_NAME)
        print(f"test_mcp_stack(): mcp_srvr_cfgs: >=>{mcp_srvr_cfgs}<=<", file=sys.stderr) # DEBUG
        native_logger.debug(f"\ntest_mcp_stack(): mcp_test_cfg: {mcp_srvr_cfgs}")

        mcp_mgr = McpServerManager(stack, mcp_srvr_cfgs, native_logger)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(native_logger)
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_mcp_tool_response = await tool_mgr.call(StdIoMcpTestServer.reverse_tool_name, tool_arguments)

        # Assert
        assert found_mcp_tool_response == expected_mcp_tool_response


@pytest.mark.asyncio
async def test_mcp_stack_multiple_calls(generate_mcp_test_config, native_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        reverse_tool_arguments    = { "aString": "The five boxing wizards jump quickly." }
        expected_reverse_response = ".ylkciuq pmuj sdraziw gnixob evif ehT"
        expected_rot13_response   = ".lyxpvhd czhw fqenmvj tavkbo rivs ruG"

        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(MCP_SERVER_NAME), native_logger)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(native_logger)
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_reverse_response = await tool_mgr.call(StdIoMcpTestServer.reverse_tool_name, reverse_tool_arguments)
        rot13_tool_arguments   = { "aString": found_reverse_response }
        found_rot13_response   = await tool_mgr.call(StdIoMcpTestServer.rot13_tool_name, rot13_tool_arguments)

        native_logger.debug(f"\ntest_mcp_stack_multiple_calls(): found_reverse_response: {found_reverse_response}")
        native_logger.debug(f"test_mcp_stack_multiple_calls(): found_rot13_response:   {found_rot13_response}")

        # Assert
        assert found_reverse_response == expected_reverse_response
        assert found_rot13_response   == expected_rot13_response


@pytest.mark.asyncio
async def test_tools_property(generate_mcp_test_config, native_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        expected_mcp_tools = [StdIoMcpTestServer.reverse_tool_name, StdIoMcpTestServer.rot13_tool_name]
        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(MCP_SERVER_NAME), native_logger)
        await mcp_mgr.launch_servers()

        # Act
        found_mcp_tools = sorted([mcp.routing_name for mcp in mcp_mgr.tools])

        # Assert
        assert found_mcp_tools == expected_mcp_tools
