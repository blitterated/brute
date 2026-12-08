#!/opt/homebrew/bin/bash

set -euo pipefail

#UVX_MCP_CMD=("mcp-hashlib")            # <-- Returns nothing for "tools/list" call.
#UVX_MCP_CMD=("hashing-mcp-server")     # <-- Fails with error about using v1 of FastMCP API.
#UVX_MCP_CMD=("mcp-cryptography")       # <-- Returns nothing for "tools/list" call.
#UVX_MCP_CMD=("shadowhash")             # <-- Returns encrypted results for "initialize" call
#UVX_MCP_CMD=("echo-mcp-server-for-testing")    # <-- Fails with error about using v1 of FastMCP API.

UVX_MCP_CMD=("mcp-server-time")
#UVX_MCP_CMD=("mcp-server-fetch")
#UVX_MCP_CMD=("mcp-testbench" "serve")

#MESSAGES=(
#  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"smoke-test","version":"1.0"}}}'
#  '{"jsonrpc":"2.0","method":"notifications/initialized"}'
#  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
#)

MESSAGES=('{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"smoke-test","version":"1.0"}}}' '{"jsonrpc":"2.0","method":"notifications/initialized"}' '{"jsonrpc":"2.0","id":2,"method":"tools/list"}')

# Pipe messages into the server and capture output
#OUTPUT=$(printf '%s\n' "${MESSAGES[@]}" | uvx "${UVX_MCP_CMD[@]}")
OUTPUT=$(printf '%s\n' "${MESSAGES[@]}" | uvx "${UVX_MCP_CMD[@]}" 2>/dev/null)

# Validate that we got responses for the requests (IDs 1 and 2)
INIT_RESP=$(echo "$OUTPUT" | grep -o '"id":[[:space:]]*1.*' | head -1)
LIST_RESP=$(echo "$OUTPUT" | grep -o '"id":[[:space:]]*2.*' | head -1)

echo -e "\nOUTPUT: ${OUTPUT}\n"
echo -e "\nINIT_RESP: ${INIT_RESP}\n"
echo -e "\nLIST_RESP: ${LIST_RESP}\n"

if [[ -n "$INIT_RESP" && -n "$LIST_RESP" ]]; then
  echo "✅ PASS: Server handled initialization and tools/list correctly."
else
  echo "❌ FAIL: Server did not respond correctly."
  exit 1
fi
