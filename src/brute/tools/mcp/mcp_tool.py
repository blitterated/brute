import functools
import sys

from mcp import ClientSession

from ..callable_tool import CallableTool
from .mcp_tool_exception import McpToolException


class McpTool(CallableTool):

    def __init__(
        self,
        server_name: str,
        routing_name: str,
        schema: dict,
        session: ClientSession
    ):
        self._server_name  = server_name
        self._routing_name = routing_name
        self._schema       = schema
        self._session      = session


    @property
    def server_name(self) -> str:
        return self._server_name


    @property
    def routing_name(self) -> str:
        return self._routing_name


    @property
    def schema(self) -> dict:
        return self._schema


    async def run(self, args: dict) -> str:
        result = await self._session.call_tool(self._routing_name, args)
        return "\n".join(c.text for c in result.content if hasattr(c, "text"))
        return ""


    def __copy__(self):
        return McpTool(
            self._server_name,
            self._routing_name,
            self._schema,
            self._session
        )


    def __str__(self):
        return "\t\n".join([
            "McpTool:",
            f"server_name: {self.server_name}",
            f"routing_name: {self.routing_name}",
            f"schema: {self.schema}"
        ])
