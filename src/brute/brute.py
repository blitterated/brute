import asyncio
import json

from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from openai import AsyncOpenAI

import brute
import brute.config as config
import brute.tools.builtins as builtins

from .config import BruteSettings # <== Redundant, but makes for cleaner code below.
from .logging import BRUTE_LOGGER_NAME, get_brute_logger
from .logging import dbugp, dbugp_json, dbug_logging # DEBUG
from .tools.mcp import McpServerManager
from .tools import ToolManager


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
        mcp_srvr_cfgs = config.load_mcp_server_config_settings_from_file(settings)

        dbugp("brute_loops: launch_user_loop(): mcp_srvr_cfgs:") # DEBUG
        dbugp_json(mcp_srvr_cfgs)

        mcp_mgr = McpServerManager(stack, mcp_srvr_cfgs)
        await mcp_mgr.launch_servers()

        tool_mgr = ToolManager()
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
            get_brute_logger().info("\nEND OF LINE")


def main() -> None:
    dbugp(f"brute_loops: main(): Launching brute") # DEBUG
    dbug_logging() # DEBUG

    settings = config.load_settings_from_config_file()

    # Entrypoint into async
    asyncio.run(launch_user_loop(settings))


if __name__ == "__main__":
    main()
