import codecs
import json
import sys

from brute.ansi import ansi


#_ENABLE_LOGGING = True
_ENABLE_LOGGING = False


def log(msg: str) -> None:
    """
    Basic logging to STDERR.

    Logging to STDOUT would corrupt the communication between the STDIO MCP server and client.
    """
    if _ENABLE_LOGGING:
        sys.stderr.write(f"{ansi.fg.bright.yellow}[STDIO_TEST_MCP]: {msg}{ansi.reset}\n")
        sys.stderr.flush()


RESPONSE_TO_INITIALIZE_CALL = {
    "protocolVersion": "2024-11-05",
    "capabilities": {
        "experimental": {},
        "prompts": {
            "listChanged": False,
        },
        "resources": {
            "subscribe": False,
            "listChanged": False,
        },
        "tools": {
            "listChanged": False,
        },
    },
    "serverInfo": {
        "name": "old_stdio_mcp_test_server",
        "version": "0.0.1",
    },
}


def generate_string_op_schema(tool_name: str) -> dict:
    """
    Generate a tool schema from a template.

    This only generates a valid tool schema for a tool that ingests and returns a string,
    """
    return {
        "name": tool_name,
        "description": f"{tool_name}.\n\nArgs:\n    aString\n",
        "inputSchema": {
            "type": "object",
            "properties": {
                "aString": {
                    "title": "aString",
                    "type": "string",
                    "description": f"The target string to {tool_name}.",
                },
            },
            "required": ["aString"],
        },
    }


REVERSE_TOOL_NAME = "reverse"
ROT13_TOOL_NAME   = "rot13"

SERVER_NAME  = "stdio_mcp_test_server"
TOOL_NAMES   = [REVERSE_TOOL_NAME, ROT13_TOOL_NAME]
TOOL_SCHEMAS = dict(zip(TOOL_NAMES, map(lambda tn: generate_string_op_schema(tn), TOOL_NAMES)))


log(f"Tool schemas: {TOOL_SCHEMAS}") # DEBUG


def emit(payload: dict) -> None:
    """
    Print one JSON object per line and flush immediately.
    """
    sys.stdout.write(json.dumps(payload, separators=(",", ":")) + "\n")
    sys.stdout.flush()
    log(f"emitted:\n{json.dumps(payload, indent=2)}") # DEBUG


def emit_result(request_id: int, result: object) -> None:
    """
    Emit a result for a request using boilerplate JSON.
    """
    if not isinstance(result, str) and not isinstance(result, dict):
        raise ValueError(f"result must be of type str or dict. {type(result)} was received.")

    emit({
       "jsonrpc": "2.0",
       "id": request_id,
       "result": result,
    })


def emit_mcp_error(message: str, code: int):
    """
    Emit a JSON result reporting an error.
    """
    emit(
        {
            "jsonrpc": "2.0",
            "id": None,
            "error": {
                "code": code,
                "message": message,
            },
        }
    )


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()

        log(f"main(): STDIO line in:\n\t{json.dumps(line, indent=2)}") # DEBUG

        if not line:
            continue

        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            emit_mcp_error(message="Parse error", code=-32700)
            continue

        log(f"main(): Incoming JSON request type: {type(request).__name__}") # DEBUG
        log(f"main(): Incoming JSON request:\n\t{request}") # DEBUG

        if not isinstance(request, dict):
            emit_mcp_error(message="Invalid Request", code=-32600)
            continue

        method = request.get("method")
        log(f"main(): {method =}") # DEBUG

        request_id = request.get("id")
        log(f"main(): {request_id =}") # DEBUG

        if method == "initialize":
            initialize_result = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": RESPONSE_TO_INITIALIZE_CALL,
            }

            log(f"emit_result(): initialize_result:\n{json.dumps(initialize_result, indent=2)}") # DEBUG

            emit(initialize_result)


        elif method == "notifications/initialized":
            # Do nothing, matching the bash script.
            log(f"emit_result(): notifications/initialized called") # DEBUG
            continue

        elif method == "tools/list":
            tools_list_response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": list(TOOL_SCHEMAS.values()),
                },
            }

            log(f"emit_result(): tools_list_response:\n{json.dumps(tools_list_response, indent=2)}") # DEBUG

            # pydantic_core._pydantic_core.ValidationError: 1 validation error for ListToolsResult
            # tools.0.inputSchema.type
            #   Input should be 'object' [type=literal_error, input_value='string', input_type=str]
            #     For further information visit https://errors.pydantic.dev/2.13/v/literal_error
            emit(tools_list_response)

        elif method == "resources/list":
            resources_list_result = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "resources": [],
                },
            }

            log(f"emit_result(): resources_list_result:\n{json.dumps(resources_list_result, indent=2)}") # DEBUG

            emit(resources_list_result)


        elif method == "prompts/list":
            prompts_list_result = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "resources": [],
                },
            }

            log(f"emit_result(): resources_list_result:\n{json.dumps(prompts_list_result, indent=2)}") # DEBUG

            emit(prompts_list_result)


        elif method == "tools/call":
            params    = request.get("params", {})
            tool_name = params.get("name", {})
            arguments = params.get("arguments", {})
            aString   = arguments.get("aString")

            aString = arguments.get("aString")

            if aString == "" or aString is None:
                emit(
                    {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": "Missing or invalid argument: aString must not be None or empty.",
                                }
                            ],
                            "isError": True,
                        },
                    }
                )
                continue

            if tool_name == "reverse":
                tool_result = aString[::-1]
                is_error    = False
            elif tool_name == "rot13":
                tool_result = codecs.encode(aString, "rot_13")
                is_error    = False
            else:
                tool_result = f"Unknown tool: {tool_name}"
                is_error    = True

            emit(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": tool_result,
                            }
                        ],
                        "isError": False,
                    },
                }
            )

        else:
            emit_mcp_error(message="Method not found", code=-32601)


if __name__ == "__main__":
    main()




