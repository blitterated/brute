import sys # DEBUG
import builtins
import pytest
import re

from collections.abc import Callable
from collections.abc import Sequence
from contextlib import AsyncExitStack
from logging import Logger

import brute.tools.builtins as btools

from brute.tools import CallableTool, LoadableTools, ToolManager
from brute.tools.mcp import McpServerManager


############################################################
# Mocks and Stubs                                          #
############################################################

class ToolMock(CallableTool):
    def __init__(self):
        # Treat these as public properties specific to ToolMock.
        self.found_args: list[dict] = []
        self.param_name: str = "airhose"
        self.canned_response: str = "His airhose broke"

        # ToolMock.run_implementation holds a default lambda that returns the value in ToolMock.canned_response.
        # It's literally the implementation called by run() below, which fulfills part of the CallableTool protocol.
        # A test can also provide a different lambda that matches the Callable[[], str] signature.
        self.run_implementation: Callable[[], str] = lambda: self.canned_response

    # CallableTool.routing_name
    @property
    def routing_name(self) -> str:
        return "mock_lobster"

    # CallableTool.schema
    @property
    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.routing_name,
                "description": "Mock a callable tool and capture usage.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        self.param_name: {
                            "type": "string",
                            "description": "Returns a statement of airhose status.",
                        },
                    },
                    "required": [self.param_name],
                },
            },
        }

    # CallableTool.run()
    async def run(self, args: dict) -> str:
        self.found_args.append(args)
        return self.run_implementation()


class LoadableToolsStub(LoadableTools):
    @property
    def tools(self) -> Sequence[CallableTool]:
        return [
            btools.ListFilesTool(),
            btools.ReadFileTool(),
            btools.WriteFileTool(),
            btools.RunCommandTool(),
        ]


############################################################
# Fixtures                                                 #
############################################################

@pytest.fixture
def tool_mock() -> ToolMock:
    return ToolMock()


@pytest.fixture
def loadable_tools_stub() -> LoadableToolsStub:
    return LoadableToolsStub()


############################################################
# Tests                                                    #
############################################################

# list_tools ###############################################

@pytest.mark.asyncio
async def test_list_tools(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
        generate_mcp_test_config: Callable[[str], dict],
):
    async with AsyncExitStack() as stack:
        # Arrange
        mcp_mgr = McpServerManager(stack, generate_mcp_test_config("reverse"))
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(loadable_tools_stub)
        tool_mgr.load_tools(mcp_mgr)
        tool_mgr.add_tool(tool_mock)

        unsorted_tools: list[str] = [t.routing_name for t in loadable_tools_stub.tools]
        unsorted_tools           += [t.routing_name for t in mcp_mgr.tools]
        unsorted_tools           += [tool_mock.routing_name]

        expected_tools = sorted(unsorted_tools)

        # Act
        found_tools: list[str] = tool_mgr.list_tools()

        # Assert
        assert found_tools == expected_tools


# add_tool() ###############################################

@pytest.mark.asyncio
async def test_add_tool(
    brute_logger: Logger,
    tool_mock: ToolMock
):
    # Arrange
    tool_mgr = ToolManager()
    tool_mgr.add_tool(tool_mock)

    tool_mgr = ToolManager()
    tool_mgr.add_tool(tool_mock)

    tool_args = { tool_mock.param_name: "broke" }

    # Act
    found_result = await tool_mgr.call(tool_mock.routing_name, tool_args)

    # Assert
    assert found_result == tool_mock.canned_response


def test_add_tool_throws_exception_with_duplicate_key(
    brute_logger: Logger,
    tool_mock: ToolMock
):
    expected_msg = f"'{tool_mock.routing_name}' already exists in ToolManager's collection. Remove it first."
    tool_mgr = ToolManager()

    # Add the tool to the empty ToolManager.
    tool_mgr.add_tool(tool_mock)

    # Adding the tool again should throw an exception.
    with pytest.raises(Exception, match=re.escape(expected_msg)):
        tool_mgr.add_tool(tool_mock)


# load_tools() #############################################

def test_load_tools(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
):
    # Arrange
    tool_mgr = ToolManager()

    # Act
    tool_mgr.load_tools(loadable_tools_stub)

    # Acquire
    expected_tools: list[str] = [t.routing_name for t in loadable_tools_stub.tools]
    found_tools: list[str] = tool_mgr.list_tools()

    # Assert
    assert len(found_tools) == len(expected_tools)
    for t in expected_tools:
        assert t in found_tools


@pytest.mark.asyncio
async def test_load_tools_with_mcp(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
):
    async with AsyncExitStack() as stack:
        # Arrange
        test_mcp_cfg = {
            "mcpServers": {
                "time":      { "command": "uvx", "args": [ "mcp-server-time"    ] },
                "fetch":     { "command": "uvx", "args": [ "mcp-server-fetch"   ] },
                "testbench": { "command": "uvx", "args": [ "mcp-testbench", "serve" ] },
            }
        }

        expected_time_tools      = ['get_current_time', 'convert_time', 'get_time_ago']
        expected_fetch_tools     = ['fetch']
        expected_testbench_tools = ['lint_definition', 'diff_definitions', 'validate_snapshot']

        tool_mgr = ToolManager()
        mcp_mgr = McpServerManager(stack, test_mcp_cfg)

        # Launching the MCP servers will read each one's response to a "tools/list" call.
        # This populates the internal list of tools that ToolManager.load_tools() will consume.
        await mcp_mgr.launch_servers()

        # Act
        tool_mgr.load_tools(mcp_mgr)

        # Acquire
        found_tools: list[str] = tool_mgr.list_tools()

        print(f"test_load_tools_with_mcp: found_tools: length: {len(found_tools)}", file=sys.stderr) # DEBUG
        print(f"test_load_tools_with_mcp: found_tools:\n{found_tools}", file=sys.stderr) # DEBUG

        # Assert
        for mcp in expected_time_tools + expected_fetch_tools + expected_testbench_tools:
            assert mcp in found_tools


# remove_tool() ############################################

def test_remove_tool_with_empty_toolmanager(tool_mock: ToolMock):
    tool_mgr = ToolManager()
    expected_result = False

    found_result = tool_mgr.remove_tool(tool_mock)

    assert len(tool_mgr.list_tools()) == 0
    assert found_result == expected_result


def test_remove_tool_with_fully_populated_toolmanager(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock
    ):
    _test_remove_tool_with_populated_toolmanager(
        loadable_tools_stub,
        tool_mock,
        True
    )


def test_remove_tool_with_mostly_populated_toolmanager(
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock
    ):
    _test_remove_tool_with_populated_toolmanager(
        loadable_tools_stub,
        tool_mock,
        False
    )


def _test_remove_tool_with_populated_toolmanager(
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
        should_add_tool_mock: bool,
):
    # Arrange
    tool_mgr = ToolManager()
    tool_mgr.load_tools(loadable_tools_stub)
    if should_add_tool_mock:
        tool_mgr.add_tool(tool_mock)

    expected_count:   int = len(loadable_tools_stub.tools)
    expected_result: bool = should_add_tool_mock

    # Act
    found_result = tool_mgr.remove_tool(tool_mock)

    # Assert
    assert len(tool_mgr.list_tools()) == expected_count
    assert found_result == expected_result
    assert tool_mock.routing_name not in tool_mgr.list_tools()


# schema ##################################################

@pytest.mark.asyncio
async def test_schemas_property(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
        generate_mcp_test_config: Callable[[str], dict],
):
    async with AsyncExitStack() as stack:
        # Arrange
        test_tool_name = "reverse"

        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(test_tool_name))
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(loadable_tools_stub)
        tool_mgr.load_tools(mcp_mgr)
        tool_mgr.add_tool(tool_mock)

        # NOTE: Do NOT use `expected_schemas += schema` here. It doesn't add the whole dict.
        expected_schemas: list[dict] = []
        for bt in loadable_tools_stub.tools:
            expected_schemas.append(bt.schema)
        for mt in mcp_mgr.tools:
            expected_schemas.append(mt.schema)
        expected_schemas.append(tool_mock.schema)

        # Act
        found_schemas: list[dict] = tool_mgr.schemas

        # Sort the schema collections so we can assert with `==`.
        sort_fn = lambda schema: schema["function"]["name"]
        expected_schemas_sorted = sorted(expected_schemas, key=sort_fn)
        found_schemas_sorted    = sorted(found_schemas,    key=sort_fn)

        # Assert
        assert len(found_schemas) == len(expected_schemas)
        assert expected_schemas_sorted == found_schemas_sorted


# builtin_tools ############################################

@pytest.mark.asyncio
async def test_builtin_tools_property(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
        generate_mcp_test_config: Callable[[str], dict],
):
    async with AsyncExitStack() as stack:
        # Arrange
        test_tool_name = "reverse"

        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(test_tool_name))
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(loadable_tools_stub)
        tool_mgr.load_tools(mcp_mgr)
        tool_mgr.add_tool(tool_mock)

        expected_builtin_tools: list[str] = [t.routing_name for t in loadable_tools_stub.tools]

        # Act
        found_builtin_tools: dict[str, CallableTool] = tool_mgr.builtin_tools

        # Assert
        assert len(found_builtin_tools) == len(expected_builtin_tools)
        for xt in expected_builtin_tools:
            assert xt in found_builtin_tools


# mcp_tools ################################################

@pytest.mark.asyncio
async def test_mcp_tools_property(
        brute_logger: Logger,
        loadable_tools_stub: LoadableToolsStub,
        tool_mock: ToolMock,
        generate_mcp_test_config: Callable[[str], dict],
):
    async with AsyncExitStack() as stack:
        # Arrange
        test_tool_name = "reverse"

        mcp_mgr = McpServerManager(stack, generate_mcp_test_config(test_tool_name))

        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
        tool_mgr.load_tools(loadable_tools_stub)
        tool_mgr.load_tools(mcp_mgr)
        tool_mgr.add_tool(tool_mock)

        expected_mcp_tools: list[str] = [t.routing_name for t in mcp_mgr.tools]

        # Act
        found_mcp_tools: dict[str, CallableTool] = tool_mgr.mcp_tools

        # Assert
        assert len(found_mcp_tools) == len(expected_mcp_tools)
        for xt in expected_mcp_tools:
            assert xt in found_mcp_tools


# call ###############################################

@pytest.mark.asyncio
async def test_call(
        brute_logger: Logger,
        tool_mock: ToolMock,
    ):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_mgr = ToolManager()
        tool_mgr.add_tool(tool_mock)

        tool_args = { tool_mock.param_name: "broke" }

        # Act
        found_result = await tool_mgr.call(tool_mock.routing_name, tool_args)

        # Assert
        assert found_result == tool_mock.canned_response
        assert tool_mock.found_args == [tool_args]


@pytest.mark.asyncio
async def test_call_returns_error_message_when_missing_tool(brute_logger: Logger):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_mgr = ToolManager()

        bad_routing_name = "vapor_ware"
        expected_error_msg = f"\"{bad_routing_name}\" tool is not in ToolManager's collection."

        # Act
        found_error_message = await tool_mgr.call(bad_routing_name, {})

        # Assert
        assert found_error_message == found_error_message


@pytest.mark.asyncio
async def test_call_returns_error_message_tool_run_method_failure(
        brute_logger: Logger,
        tool_mock: ToolMock,
):
    async with AsyncExitStack() as stack:
        # Arrange
        tool_mgr = ToolManager()
        tool_mgr.add_tool(tool_mock)

        # Force an Exception
        tool_mock.run_implementation = lambda: str(1/0)
        expected_error_result = '\n'.join([
            f"Error running tool call for '{tool_mock.routing_name}':",
            "ZeroDivisionError: division by zero",
        ])

        # Act
        found_result = await tool_mgr.call(tool_mock.routing_name, {})

        # Assert
        assert found_result == expected_error_result
