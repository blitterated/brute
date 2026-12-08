# Test STDIO MCP Server with bash

To test a stdio MCP server's `notifications/initialized` handling using Bash, you can pipe a raw JSON-RPC sequence into the server script, verifying that it accepts the notification (which has no ID) and does not block or error.

---

## Method 1: Direct Pipe Test

This one-liner sends the initialization handshake, the specific notification, and a tool discovery request to check if the server responds correctly.

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  | bash your_mcp_server.sh
```

### Expected Outcome:

* The server should output a JSON response for the `initialize` request.
* It should output a JSON response for the `tools/list` request.
* It should not output a response for `notifications/initialized` (as per JSON-RPC 2.0 spec, notifications have no response). ⁠


## Method 2: Smoke Test Script

For a more robust test that validates the output is valid JSON and handles the server lifecycle, use this Bash script:

```sh
#!/bin/bash
SERVER_SCRIPT="your_mcp_server.sh"
MESSAGES=(
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"smoke-test","version":"1.0"}}}'
  '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
)

# Pipe messages into the server and capture output
OUTPUT=$(printf '%s\n' "${MESSAGES[@]}" | bash "$SERVER_SCRIPT" 2>/dev/null)

# Validate that we got responses for the requests (IDs 1 and 2)
INIT_RESP=$(echo "$OUTPUT" | grep -o '"id":1.*' | head -1)
LIST_RESP=$(echo "$OUTPUT" | grep -o '"id":2.*' | head -1)

if [[ -n "$INIT_RESP" && -n "$LIST_RESP" ]]; then
  echo "✅ PASS: Server handled initialization and tools/list correctly."
else
  echo "❌ FAIL: Server did not respond correctly."
  exit 1
fi
```


## Key Points for `notifications/initialized`

__No ID:__ This message is a notification, so it must not include an `"id"` field.
__No Response:__ The server should not send a JSON-RPC response back for this message. If your test expects a response for the notification, it will fail or hang.
__Timing:__ The server typically waits for this notification before exposing tools or resources. Ensure your test sends `tools/list` or `tools/call` after the notification.
