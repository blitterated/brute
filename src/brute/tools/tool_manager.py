from contextlib import AsyncExitStack
from pathlib import Path

from .callable_tool import CallableTool
from .loadable_tools import LoadableTools
from ..logging import Loggable
from .builtins import BuiltinTool
from .mcp import McpTool


class ToolManager:
    def __init__(self, log: Loggable):
        self._log: Loggable = log
        self._tools: dict[str, CallableTool] = {}


    def list_tools(self) -> list[str]:
        return sorted(list(self._tools.keys()))


    def add_tool(self, tool: CallableTool) -> None:

        self._log.debug(f"ToolManager: add_tool(): '{tool.routing_name}'") # DEBUG
        if len(self._tools) < 1: # DEBUG
            self._log.debug("\t__no tools found__") # DEBUG
        for t_name in self._tools.keys(): # DEBUG
            self._log.debug(f"\t{t_name}'") # DEBUG

        if tool.routing_name in self._tools:
            raise Exception(f"'{tool.routing_name}' already exists in ToolManager's collection. Remove it first.")

        self._tools[tool.routing_name] = tool


    def load_tools(self, loadable: LoadableTools) -> None:
        for tool in loadable.tools:
            self._log.debug(f"ToolManager: load_tools(): '{tool.routing_name}'") # DEBUG
            self.add_tool(tool)


    def remove_tool(self, tool: CallableTool) -> bool:
        tool_found = False

        if tool.routing_name in self._tools:
            del self._tools[tool.routing_name]
            tool_found = True

        return tool_found


    @property
    def schemas(self) -> list[dict]:
        return [tool.schema for _, tool in self._tools.items()]


    @property
    def builtin_tools(self) -> dict[str, CallableTool]:
        return {k: v for k, v in self._tools.items() if isinstance(v, BuiltinTool)}


    @property
    def mcp_tools(self) -> dict[str, CallableTool]:
        return {k: v for k, v in self._tools.items() if isinstance(v, McpTool)}


    async def call(self, name: str, args: dict) -> str:
        """Call a CallableTool in the ToolManager's collection."""
        self._log.info(f"Tool Call Request:\n\t{name}({args}")

        # TODO: Why do we bail if the tool doesn't exist, but return an error string for any other error?
        #
        #       Mainly b/c we should never see a missing tool in regular usage. It's truly exceptional.
        #       The ones returned as a string are a result of calling a tool's run() method. Any one of
        #       those could be an MCP tool calling across a network.
        #
        #       But still, this really needs to be thought out. Considering a Result monad approach.

        # Bail if tool doesn't exist
        if not name in self._tools:
            raise Exception(f"\"{name}\" tool is not in ToolManager's collection.")

        try:
            return await self._tools[name].run(args)
        except Exception as ex:
            return f"Error running tool call for '{name}':\n{type(ex).__name__}: {ex}"
