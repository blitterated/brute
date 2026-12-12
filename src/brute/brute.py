import asyncio
import json

from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from openai import AsyncOpenAI
from pathlib import Path

import brute
import brute.tools.builtins as builtins

#from .logging import Loggable
from .logging import StdErrLogger
from .tools.mcp import McpServerManager
from .tools import ToolManager


LOG = StdErrLogger()


async def run_agent_loop(
    client: AsyncOpenAI,
    tool_mgr: ToolManager,
    messages: list,
) -> str:
    """
    Agentic loop for processing a given prompt request's tool calls.

    Loops over tool calls and processes them.
    Returns final result from model.
    """

    while True:
        response = await client.chat.completions.create(
            model=brute.MODEL,
            messages=messages,
            tools=tool_mgr.schemas,
        )
        response_msg = response.choices[0].message
        messages.append(response_msg)

        # No tool calls means the model finished and gave us an answer.
        if not response_msg.tool_calls:
            return response_msg.content or "(Response.content is empty)"

        # tool_call: openai.types.chat.chat_completion_message_function_tool_call.ChatCompletionMessageFunctionToolCall
        for tool_call in response_msg.tool_calls:

            LOG.debug(f"run_agent_loop(): tool_call:\n{tool_call}\n") # DEBUG

            result = await tool_mgr.call(
                tool_call.function.name,
                json.loads(tool_call.function.arguments)
            )

            LOG.info(f"brute: Tool Call Result:\n\t{result}\n")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })


async def run_user_loop(
    client: AsyncOpenAI,
    tool_mgr: ToolManager,
    messages: list,
) -> None:
    """
    Continuous loop for handling successive user inputs.

    Captures prompting from user.
    Appends prompt to message history.
    Sends above into agent loop.
    Shows the result.
    """
    while True:
        user_input = await asyncio.to_thread(input, "\nYou: ")

        if user_input.strip().lower() in ("exit", "quit"):
            break

        messages.append({"role": "user", "content": user_input})
        response = await run_agent_loop(client, tool_mgr, messages)
        print(f"\nBot> {response}\n")


def _locate_project_root_folder() -> Path:
    current_folder = Path(__file__).resolve().parent
    while current_folder != current_folder.parent:
        if (current_folder / "pyproject.toml").exists():
            return current_folder
        current_folder = current_folder.parent
    raise FileNotFoundError("project root not found.")


async def launch_user_loop() -> None:
    """
    Initialize and enter the user loop.

    Creates a client.
    Creates the messages array and initializes with system prompt.
    Enters the user prompt loop.
    """
    async with AsyncExitStack() as stack:
        project_root = _locate_project_root_folder()
        mcp_cfg_path = project_root / "mcp_servers.json"

        LOG.debug(f"\nbrute: launch_user_loop(): mcp_cfg_path:\n{mcp_cfg_path}") # DEBUG

        mcp_mgr = McpServerManager(stack, mcp_cfg_path, LOG)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(LOG)
        tool_mgr.add_tool(builtins.ListFilesTool())
        tool_mgr.add_tool(builtins.ReadFileTool())
        tool_mgr.add_tool(builtins.WriteFileTool())
        tool_mgr.add_tool(builtins.RunCommandTool())
        tool_mgr.load_tools(mcp_mgr)

        client = brute.client.create_async()
        messages = [{"role": "system", "content": brute.SYSTEM_PROMPT}]

        print("I am brute! Quit with 'exit', 'quit', or Ctrl-c.\n")

        try:
            await run_user_loop(client, tool_mgr, messages)
        except(EOFError, KeyboardInterrupt):
            LOG.info("\nEND OF LINE")


def main() -> None:
    # Entrypoint into async
    asyncio.run(launch_user_loop())


if __name__ == "__main__":
    main()
