import codecs
import json
import sys

from brute.ansi import ansi


#_ENABLE_LOGGING = True
_ENABLE_LOGGING = False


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
        "name": "stdio_mcp_test_server",
        "version": "0.0.2",
    },
}


def generate_string_op_schema(tool_name: str) -> dict:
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


def log(msg: str) -> None:
    if _ENABLE_LOGGING:
        sys.stderr.write(f"{ansi.fg.bright.yellow}[BROKEN_STDIO_TEST_MCP]: {msg}{ansi.reset}\n")
        sys.stderr.flush()


REVERSE_TOOL_NAME = "reverse"
ROT13_TOOL_NAME   = "rot13"

SERVER_NAME  = "broken_stdio_mcp_test_server"
TOOL_NAMES   = [REVERSE_TOOL_NAME, ROT13_TOOL_NAME]
TOOL_SCHEMAS = dict(zip(TOOL_NAMES, map(lambda tn: generate_string_op_schema(tn), TOOL_NAMES)))
log(f"Tool schemas: {TOOL_SCHEMAS}") # DEBUG


def emit(payload: dict) -> None:
    """Print one JSON object per line and flush immediately."""
    sys.stdout.write(json.dumps(payload, separators=(",", ":")))
    sys.stdout.flush()
    log(f"emitted:\n{json.dumps(payload, indent=2)}") # DEBUG


def emit_result(request_id: int, result: object) -> None:
    if not isinstance(result, str) and not isinstance(result, dict):
        raise ValueError(f"result must be of type str or dict. {type(result)} was received.")

    response_result = {
       "jsonrpc": "2.0",
       "id": request_id,
       "result": result,
    }

    log(f"emit_result(): \n{json.dumps(response_result, indent=2)}") # DEBUG

    emit(response_result)


def emit_tool_call_result(request_id: int, text: str, is_error: bool) -> None:
    emit({
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": text,
                }
            ],
            "isError": is_error,
        }
    })


def emit_mcp_error(message: str, code: int):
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


def extract_message_from_json(json_req) -> str:
    method = json_req.get("method")
    log(f"extract_message_from_json(): {method = }") # DEBUG
    return method


def extract_request_id_from_json(json_req) -> int:
    request_id_raw = json_req.get("id")
    log(f"extract_request_id_from_json(): {request_id_raw = }") # DEBUG
    request_id = int(request_id_raw)
    return request_id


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

        method = extract_message_from_json(request)

        if method == "notifications/initialized":
            continue

        request_id = extract_request_id_from_json(request)

        if method == "initialize":
            emit_result(request_id, RESPONSE_TO_INITIALIZE_CALL)

        elif method == "tools/list":
            emit_result(request_id, {"tools": list(TOOL_SCHEMAS.values())})

        elif method == "resources/list":
            # We're not serving any resources
            emit_result(request_id, {"resources": []})

        elif method == "prompts/list":
            # We're not serving any prompts
            emit_result(request_id, {"prompts": []})

        elif method == "tools/call":
            params    = request.get("params", {})
            tool_name = params.get("name", {})
            arguments = params.get("arguments", {})
            aString   = arguments.get("aString")

            if aString == "" or aString is None:
                err_text: str = "Missing or invalid argument: aString must not be None or empty."
                emit_tool_call_result(request_id, err_text, True)
                continue

            tool_result = "You should never see this text as a tool_result."
            if tool_name == REVERSE_TOOL_NAME:
                tool_result = aString[::-1]
                is_error    = False
            elif tool_name == ROT13_TOOL_NAME:
                tool_result = codecs.encode(aString, "rot_13")
                is_error    = False
            else:
                tool_result = f"Unknown tool: {tool_name}"
                is_error    = True

            emit_tool_call_result(request_id, f"\n{tool_result}", is_error)

        else:
            emit_mcp_error(message="Method not found", code=-32601)


if __name__ == "__main__":
    main()


# Example of an incoming tool call:
#
#   {
#     "jsonrpc": "2.0",
#     "id": 3,
#     "method": "tools/call",
#     "params": {
#       "name": "reverse",
#       "arguments": {
#         "aString": "Pack my box with five dozen liquor jugs!"
#       }
#     }
#   }
