import textwrap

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
        """
        Returns a list of names of tools managed by ToolManager.
        """
        return sorted(list(self._tools.keys()))


    def add_tool(self, tool: CallableTool) -> None:
        """
        Adds a tool to ToolManager's collection of managed tools.
        """
        if tool.routing_name in self._tools:
            raise Exception(f"'{tool.routing_name}' already exists in ToolManager's collection. Remove it first.")

        self._tools[tool.routing_name] = tool


    def load_tools(self, loadable: LoadableTools) -> None:
        """
        Load all tools provided by a LoadableTools implementation.
        """
        for tool in loadable.tools:
            self.add_tool(tool)


    def remove_tool(self, tool: CallableTool) -> bool:
        """
        Removes a tool from ToolManager's collection of managed tools.
        """
        tool_found = False

        if tool.routing_name in self._tools:
            del self._tools[tool.routing_name]
            tool_found = True

        return tool_found


    @property
    def schemas(self) -> list[dict]:
        """
        Returns a list of schemas of all tools managed by ToolManager.
        """
        return [tool.schema for _, tool in self._tools.items()]


    @property
    def builtin_tools(self) -> dict[str, CallableTool]:
        """
        Returns a dictionary of all BuiltinTools managed by ToolManager.
        """
        return {k: v for k, v in self._tools.items() if isinstance(v, BuiltinTool)}


    @property
    def mcp_tools(self) -> dict[str, CallableTool]:
        """
        Returns a dictionary of all McpTools managed by ToolManager.
        """
        return {k: v for k, v in self._tools.items() if isinstance(v, McpTool)}


    async def call(self, name: str, args: dict) -> str:
        """
        Call a CallableTool in the ToolManager's collection.
        """

        self._log.info(f"ToolManager.call(): Request: {name}({args})")

        # TODO: Why do we bail if the tool doesn't exist, but return an error string for any other error?
        #
        #       Mainly b/c we should never see a missing tool in regular usage. It's truly exceptional.
        #       The ones returned as a string are a result of calling a tool's run() method. Any one of
        #       those could be an MCP tool calling across a network.
        #
        #       But still, this really needs to be thought out. Considering a Result monad approach.
        #
        #       UPDATE: Code has been moved to the top of the try block below. That way, if the tool doesn't
        #       exist in ToolManager's collection, the model will receive the error and can try another tool.
        try:
            if not name in self._tools:
                self._log.error(f"ToolManager.call(): The tool \"{name}\" was not found in ToolManager's collection.")
                raise Exception(f"\"{name}\" tool is not available.")

            response = await self._tools[name].run(args)
            formatted_resp = textwrap.indent(response, '\t')
            self._log.info(f"ToolManager.call(): Response:\n{formatted_resp}\n")
            return response
        except Exception as ex:
            return f"Error running tool call for '{name}':\n{type(ex).__name__}: {ex}"
