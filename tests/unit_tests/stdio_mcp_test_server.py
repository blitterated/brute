import codecs
import json
import sys

from brute.ansi import ansi


class StdIoMcpTestServerMeta(type):
    """
    Metaclass for StdIoMcpTestServer.

    It contains the poor man's version of static properties for StdIoMcpTestServer.
    """


    @property
    def server_name(self) -> str:
        return "stdio_mcp_test_server"


    @property
    def reverse_tool_name(self) -> str:
        return "reverse"


    @property
    def rot13_tool_name(self) -> str:
        return "rot13"


    @property
    def tool_names(self):
        return [self.reverse_tool_name, self.rot13_tool_name]


    @property
    def tool_schemas(self):
        map_fn = map(lambda tn: self.generate_string_op_schema(tn), self.tool_names)
        return dict(zip(self.tool_names, map_fn))


    @property
    def initialize_response(self) -> dict:
        return {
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
                "version": "0.0.1",
            },
        }


    def generate_string_op_schema(self, tool_name: str) -> dict:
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


class StdIoMcpTestServer(metaclass=StdIoMcpTestServerMeta):
    """
    A simple STDIO MCP server for testing purposes.
    """


    def __init__(self, enable_logging: bool):
        #self.meta = type(StdIoMcpTestServer)
        self.logging_enabled = enable_logging


    def log(self, msg: str) -> None:
        """
        Basic logging to STDERR.

        Logging to STDOUT would corrupt the communication between the STDIO MCP server and client.
        """
        if self.logging_enabled:
            sys.stderr.write(f"{ansi.fg.bright.yellow}[STDIO_TEST_MCP]: {msg}{ansi.reset}\n")
            sys.stderr.flush()


    def emit(self, payload: dict) -> None:
        """
        Print one JSON object per line and flush immediately.
        """
        sys.stdout.write(json.dumps(payload, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        self.log(f"emitted:\n{json.dumps(payload, indent=2)}") # DEBUG


    def emit_result(self, request_id: int, result: object) -> None:
        """
        Emit a result for a request using boilerplate JSON.
        """
        if not isinstance(result, str) and not isinstance(result, dict):
            raise ValueError(f"result must be of type str or dict. {type(result)} was received.")

        self.emit({
           "jsonrpc": "2.0",
           "id": request_id,
           "result": result,
        })


    def emit_tool_call_result(self, request_id: int, text: str, is_error: bool) -> None:
        self.emit({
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


    def emit_mcp_error(self, message: str, code: int):
        """
        Emit a JSON result reporting an error.
        """
        self.emit(
            {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": code,
                    "message": message,
                },
            }
        )


    def extract_request_id_from_json(self, json_req) -> int:
        request_id_raw = json_req.get("id")
        self.log(f"extract_request_id_from_json(): {request_id_raw = }") # DEBUG
        request_id = int(request_id_raw)
        return request_id


    def main(self) -> None:
        for raw_line in sys.stdin:
            line = raw_line.strip()

            self.log(f"main(): STDIO line in:\n\t{json.dumps(line, indent=2)}") # DEBUG

            if not line:
                continue

            try:
                request = json.loads(line)
            except json.JSONDecodeError:
                self.emit_mcp_error(message="Parse error", code=-32700)
                continue

            self.log(f"main(): Incoming JSON request type: {type(request).__name__}") # DEBUG
            self.log(f"main(): Incoming JSON request:\n\t{request}") # DEBUG

            if not isinstance(request, dict):
                self.emit_mcp_error(message="Invalid Request", code=-32600)
                continue

            method = request.get("method")
            self.log(f"main(): {method =}") # DEBUG

            if method == "notifications/initialized":
                # Nothing else to do except log the call.
                self.log(f"emit_result(): notifications/initialized called") # DEBUG
                continue

            request_id: int = self.extract_request_id_from_json(request)
            self.log(f"main(): {request_id =}") # DEBUG

            if method == "initialize":
                self.emit_result(request_id, StdIoMcpTestServer.initialize_response)

            elif method == "tools/list":
                tools_list: dict = { "tools": list(StdIoMcpTestServer.tool_schemas.values()) }
                self.emit_result(request_id, tools_list)

            elif method == "resources/list":
                # We're not serving any resources.
                self.emit_result(request_id, { "resources": [] })

            elif method == "prompts/list":
                # We're not serving any resources.
                self.emit_result(request_id, { "prompts": [] })


            elif method == "tools/call":
                params    = request.get("params", {})
                tool_name = params.get("name", {})
                arguments = params.get("arguments", {})
                aString   = arguments.get("aString")

                if aString == "" or aString is None:
                    err_text: str = "Missing or invalid argument: aString must not be None or empty."
                    self.emit_tool_call_result(request_id, err_text, True)
                    continue

                if tool_name == StdIoMcpTestServer.reverse_tool_name:
                    tool_result = aString[::-1]
                    is_error    = False

                elif tool_name == StdIoMcpTestServer.rot13_tool_name:
                    tool_result = codecs.encode(aString, "rot_13")
                    is_error    = False

                else:
                    tool_result = f"Unknown tool: {tool_name}"
                    is_error    = True

                self.emit_tool_call_result(request_id, tool_result, is_error)

            else:
                self.emit_mcp_error(message="Method not found", code=-32601)


if __name__ == "__main__":
    enable_logging: bool = False
    StdIoMcpTestServer(enable_logging).main()
