import asyncio
import json
import tomllib

from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from openai import AsyncOpenAI
from pathlib import Path

import brute
import brute.config as config
import brute.tools.builtins as builtins

from .config import BruteSettings # <== Redundant, but makes for cleaner code below.
from .logging import StdErrLogger
from .tools.mcp import McpServerManager
from .tools import ToolManager


LOG = StdErrLogger()


async def run_agent_loop(
    client: AsyncOpenAI,
    tool_mgr: ToolManager,
    messages: list,
    settings: BruteSettings,
) -> str:
    """
    Agentic loop for processing a given prompt request's tool calls.

    Loops over tool calls and processes them.
    Returns final result from model.
    """

    while True:
        response = await client.chat.completions.create(
            model=settings.local_models.default,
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
            result = await tool_mgr.call(
                tool_call.function.name,
                json.loads(tool_call.function.arguments)
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })


async def run_user_loop(
    client: AsyncOpenAI,
    tool_mgr: ToolManager,
    messages: list,
    settings: BruteSettings,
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
        response = await run_agent_loop(client, tool_mgr, messages, settings)
        print(f"\nBot> {response}\n")


def _locate_project_root_folder() -> Path:
    current_folder = Path(__file__).resolve().parent
    while current_folder != current_folder.parent:
        if (current_folder / "pyproject.toml").exists():
            return current_folder
        current_folder = current_folder.parent
    raise FileNotFoundError("project root not found.")


async def launch_user_loop(
    settings: BruteSettings,
) -> None:
    """
    Initialize and enter the user loop.

    Creates a client.
    Creates the messages array and initializes with system prompt.
    Enters the user prompt loop.
    """
    async with AsyncExitStack() as stack:
        project_root = _locate_project_root_folder()
        mcp_cfg_path = project_root / "config" / settings.mcp.mcp_server_config

        LOG.info(f"\nbrute config path: {mcp_cfg_path}")

        mcp_mgr = McpServerManager(stack, mcp_cfg_path, LOG)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager(LOG)
        tool_mgr.add_tool(builtins.ListFilesTool())
        tool_mgr.add_tool(builtins.ReadFileTool())
        tool_mgr.add_tool(builtins.WriteFileTool())
        tool_mgr.add_tool(builtins.RunCommandTool())
        tool_mgr.load_tools(mcp_mgr)

        client = brute.client.create_async(settings)
        messages = [{"role": "system", "content": settings.prompts.system}]

        print("I am brute! Quit with 'exit', 'quit', or Ctrl-c.\n")

        try:
            await run_user_loop(client, tool_mgr, messages, settings)
        except(EOFError, KeyboardInterrupt):
            LOG.info("\nEND OF LINE")


# TODO: move to config module
def _load_settings_from_config_file() -> BruteSettings:
    project_root_path = _locate_project_root_folder()
    brute_config_path = project_root_path / config.CONFIG_DIR_NAME / config.CONFIG_FILENAME
    with open(brute_config_path, "rb") as bcfg:
        raw_config = tomllib.load(bcfg)
    settings = config.load_settings(raw_config)
    return settings


def main() -> None:
    settings = _load_settings_from_config_file()

    # Entrypoint into async
    asyncio.run(launch_user_loop(settings))


if __name__ == "__main__":
    main()
