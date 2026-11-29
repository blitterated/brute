import asyncio
import json

from collections.abc import Sequence
from copy import copy
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pathlib import Path

import brute

from ..callable_tool import CallableTool
from ...logging import Loggable
from ..loadable_tools import LoadableTools
from .mcp_tool import McpTool


class McpServerManager(LoadableTools):
    def __init__(self, stack: AsyncExitStack, mcp_cfg_path: Path, log: Loggable):
        self._stack: AsyncExitStack = stack
        self._log: Loggable = log

        mcp_cfg_json: str   = mcp_cfg_path.read_text(encoding="utf-8")
        mcp_cfgs: dict      = json.loads(mcp_cfg_json)
        mcp_srvr_cfgs: dict = mcp_cfgs["mcpServers"]
        self._mcp_configs: dict = mcp_srvr_cfgs

        self._mcp_tools: list[McpTool] = []


    @property
    def tools(self) -> Sequence[CallableTool]:
        """
        Return a shallow copy list of tools managed by McpServerManager instance.
        """
        return copy(self._mcp_tools)


    def _generate_tool_schema(self, tool) -> dict:
        """
        Generate a tool schema that can be sent to a model API like OpenAI's or Anthropic's.
        """
        return {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            },
        }

    def _get_server_params_from_spec(self, spec: dict) -> StdioServerParameters:
        """
        Generate model API ready paramters from the spec.

        The spec parameter is the command and arguments used to run a particular MCP server.
        """
        self._log.info(f"McpServerManager: _get_server_params_from_spec():\n\tcommand: {spec['command']}\n\targs: {spec['args']}") # DEBUG
        return StdioServerParameters(command=spec["command"], args=spec["args"])


    async def _start_server(self, params: StdioServerParameters) -> ClientSession:
        """
        Launch an MCP server process in an async context.
        """

        self._log.info(f"McpServerManager: _start_server(): params:\n\t{params}") # DEBUG
        self._log.info(f"McpServerManager: _start_server(): Gather read/write streams") # DEBUG

        read, write = await self._stack.enter_async_context(stdio_client(params))

        self._log.info(f"\tasync context read type:  {type(read).__name__}") # DEBUG
        self._log.info(f"\tasync context write type: {type(write).__name__}") # DEBUG

        self._log.info(f"McpServerManager: _start_server(): Entering async context") # DEBUG
        session = await self._stack.enter_async_context(ClientSession(read, write))

        self._log.info(f"\tasync context session type: {type(session).__name__}") # DEBUG

        self._log.info(f"McpServerManager: _start_server(): Initialize session") # DEBUG
        await session.initialize()

        self._log.info(f"McpServerManager: _start_server(): Server started") # DEBUG

        return session


    async def launch_servers(self) -> None:
        """
        Read in mcpServers.json config, fetch tool schemas, and launch each MCP server.
        """
        if len(self._mcp_configs) < 1:
            self._log.warn("WARNING: mcpServers.json is empty.")

        for server, spec in self._mcp_configs.items():

            self._log.info(f"McpServerManager: launch_servers():\n\tserver: {server}\n\tspec:   {spec}") # DEBUG

            params = self._get_server_params_from_spec(spec)

            # Start the MCP server and capture its session instance.
            try:
                self._log.info(f"McpServerManager: launch_servers(): Starting server") # DEBUG
                session = await self._start_server(params)
                self._log.info(f"McpServerManager: launch_servers(): Server started") # DEBUG
            except Exception as ex:
                self._log.error(f"ERROR: launch_servers() failed to start '{server}'\n{ex}")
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
            self._log.warn(f"\nMcpServerManager: launch_servers(): Adding MCP tools for {server}") # DEBUG
            for tool in new_tools:
                schema = self._generate_tool_schema(tool)

                self._log.info(f"\t{tool.name}") # DEBUG
                self._log.debug(f"\t\t{schema}") # DEBUG

                self._mcp_tools.append(McpTool(server, tool.name, schema, session))

            self._log.info(f"MCP connected '{server}': {[tl.name for tl in new_tools]}")
