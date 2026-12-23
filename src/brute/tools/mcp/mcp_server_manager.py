import asyncio
import json
import logging

from collections.abc import Sequence
from copy import copy
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pathlib import Path

from ...logging import get_brute_logger
from ...logging import dbugp, dbugp_json # DEBUG
from ..callable_tool import CallableTool
from ..loadable_tools import LoadableTools
from .mcp_tool import McpTool


class McpServerManager(LoadableTools):
    def __init__(self, stack: AsyncExitStack, mcp_server_config: dict):
        self._stack: AsyncExitStack    = stack
        self._log: logging.Logger      = get_brute_logger()
        self._mcp_server_config: dict  = self._extract_mcp_server_configs(mcp_server_config)
        self._mcp_tools: list[McpTool] = []

        dbugp(f"McpServerManager: init(): _mcp_server_config(): mcp_srvr_cfgs:") # DEBUG
        dbugp_json(self._mcp_server_config) # DEBUG


    # LoadableTools.tools -> Sequence[CallableTool]
    @property
    def tools(self) -> Sequence[CallableTool]:
        """
        Return a shallow copy list of tools managed by McpServerManager instance.
        """

        dbugp("McpServerManager: tools: _mcp_tools:")           # DEBUG
        for mcp in self._mcp_tools:                             # DEBUG
            dbugp(f"    {mcp.server_name}::{mcp.routing_name}") # DEBUG

        return copy(self._mcp_tools)


    def _generate_tool_schema(self, tool) -> dict:
        """
        Generate a tool schema that can be sent to a model API like OpenAI's or Anthropic's.
        """
        return {
            "type": "function",
            "function": {
                "name":        tool.name,
                "description": tool.description,
                "parameters":  tool.input_schema,
            },
        }

    def _extract_mcp_server_configs(self, mcp_server_config: dict) -> dict:
        mcp_servers_key = "mcpServers"

        # TODO: cover with test
        if len(mcp_server_config) < 1:
            dbugp("McpServerManager: _extract_mcp_server_configs(): WARNING: mcp_servers.json is empty.") # DEBUG
            self._log.warning("WARNING: mcp_servers.json is empty.")
            return {}

        # TODO: cover with test
        if mcp_servers_key not in mcp_server_config:
            dbugp(f"McpServerManager: _extract_mcp_server_configs(): WARNING: mcp_servers.json is missing the \"{mcp_servers_key}\" key.") # DEBUG
            self._log.warning(f"WARNING: mcp_servers.json is missing the \"{mcp_servers_key}\" key.")
            return {}

        mcp_server_configs = mcp_server_config["mcpServers"]

        # TODO: cover with test
        if len(mcp_server_configs) < 1:
            dbugp(f"McpServerManager: _extract_mcp_server_configs(): WARNING: the \"{mcp_servers_key}\" in mcp_servers.json is empty.") # DEBUG
            self._log.warning(f"WARNING: the \"{mcp_servers_key}\" in mcp_servers.json is empty.")
            return mcp_server_configs

        return mcp_server_configs


    def _get_server_params_from_spec(self, spec: dict) -> StdioServerParameters:
        """
        Generate model API ready paramters from the spec.

        The spec parameter is the command and arguments used to run a particular MCP server.
        """
        return StdioServerParameters(command=spec["command"], args=spec["args"])


    async def _start_server(self, params: StdioServerParameters) -> ClientSession:
        """
        Launch an MCP server process in an async context.
        """
        read, write = await self._stack.enter_async_context(stdio_client(params))
        session = await self._stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        return session


    async def launch_servers(self) -> None:
        """
        Read in mcpServers.json config, fetch tool schemas, and launch each MCP server.
        """
        for server, spec in self._mcp_server_config.items():
            params = self._get_server_params_from_spec(spec)

            # Start the MCP server and capture its session instance.
            try:
                session = await self._start_server(params)
            except Exception as ex:
                continue

            # Gather tool schemas from each MCP server process.
            try:
                # TODO: Tap into session's tool pagination with `cursor=` parameter.
                list_tools_result = (await session.list_tools())
                new_tools = list_tools_result.tools
            except Exception as ex:
                self._log.error(f"ERROR: session.list_tools() failed: '{server}'\n{ex}")
                continue

            # Build the McpTools
            for tool in new_tools:
                schema = self._generate_tool_schema(tool)
                self._mcp_tools.append(McpTool(server, tool.name, schema, session))

            self._log.info(f"MCP launched: '{server}': {[tl.name for tl in new_tools]}")
