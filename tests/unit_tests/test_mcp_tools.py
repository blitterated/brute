import asyncio
import json
import pytest
import re

from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from pathlib import Path

from brute.logging import StdErrLogger
from brute.tools import ToolManager
from brute.tools.mcp import McpServerManager

#from .stdio_mcp_test_server import SERVER_NAME as mcp_server_name
#from .stdio_mcp_test_server import TOOL_NAMES as mcp_tool_names

mcp_server_name = "reverse"
mcp_tool_names  = ["reverse", "rot13"]


@pytest.mark.asyncio
async def test_mcp_stack(generateMcpTestConfigFile, std_err_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_name = "reverse"
        tool_arguments = { "aString": "Pack my box with five dozen liquor jugs!" }
        expected_mcp_tool_response = "!sguj rouqil nezod evif htiw xob ym kcaP"

        mcp_mgr = McpServerManager(stack, generateMcpTestConfigFile(mcp_server_name), std_err_logger)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(std_err_logger)
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_mcp_tool_response = await tool_mgr.call(tool_name, tool_arguments)

        # Assert
        assert found_mcp_tool_response == expected_mcp_tool_response


@pytest.mark.asyncio
async def test_mcp_stack_multiple_calls(generateMcpTestConfigFile, std_err_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        reverse_tool_name         = "reverse"
        rot13_tool_name           = "rot13"
        reverse_tool_arguments    = { "aString": "The five boxing wizards jump quickly." }
        expected_reverse_response = ".ylkciuq pmuj sdraziw gnixob evif ehT"
        expected_rot13_response   = ".lyxpvhd czhw fqenmvj tavkbo rivs ruG"

        mcp_mgr = McpServerManager(stack, generateMcpTestConfigFile(mcp_server_name), std_err_logger)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(std_err_logger)
        tool_mgr.load_tools(mcp_mgr)

        # Act
        found_reverse_response = await tool_mgr.call(reverse_tool_name, reverse_tool_arguments)
        rot13_tool_arguments   = { "aString": found_reverse_response }
        found_rot13_response   = await tool_mgr.call(rot13_tool_name, rot13_tool_arguments)

        std_err_logger.warn(f"\ntest_mcp_stack_multiple_calls(): found_reverse_response: {found_reverse_response}")
        std_err_logger.warn(f"test_mcp_stack_multiple_calls(): found_rot13_response:   {found_rot13_response}")

        # Assert
        assert found_reverse_response == expected_reverse_response
        assert found_rot13_response   == expected_rot13_response


@pytest.mark.asyncio
async def test_tools_property(generateMcpTestConfigFile, std_err_logger):
    async with AsyncExitStack() as stack:
        # Arrange
        expected_mcp_tools = sorted(mcp_tool_names)

        mcp_mgr = McpServerManager(stack, generateMcpTestConfigFile(mcp_server_name), std_err_logger)
        await mcp_mgr.launch_servers()

        # Act
        found_mcp_tools = sorted([mcp.routing_name for mcp in mcp_mgr.tools])

        # Assert
        assert found_mcp_tools == expected_mcp_tools
