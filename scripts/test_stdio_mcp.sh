#!/opt/homebrew/bin/bash

set -euo pipefail

#UVX_MCP_CMD=("mcp-hashlib")                    # <-- Returns nothing for "tools/list" call.
#UVX_MCP_CMD=("hashing-mcp-server")             # <-- Fails with error about using v1 of FastMCP API.
#UVX_MCP_CMD=("mcp-cryptography")               # <-- Returns nothing for "tools/list" call.
#UVX_MCP_CMD=("shadowhash")                     # <-- Returns encrypted results for "initialize" call
#UVX_MCP_CMD=("echo-mcp-server-for-testing")    # <-- Fails with error about using v1 of FastMCP API.

UVX_MCP_CMD=("mcp-server-time")
#UVX_MCP_CMD=("mcp-server-fetch")
#UVX_MCP_CMD=("mcp-testbench" "serve")

MESSAGES=(
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"smoke-test","version":"1.0"}}}'
  '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
)

# Pipe messages into the server and capture output
#OUTPUT=$(printf '%s\n' "${MESSAGES[@]}" | uvx "${UVX_MCP_CMD[@]}")
OUTPUT=$(printf '%s\n' "${MESSAGES[@]}" | uvx "${UVX_MCP_CMD[@]}" 2>/dev/null)

# Separate responses into an array.
#IFS=$'\n' read -r -a RESPONSES <<< "${OUTPUT}" # <==  < Bash 4.x
mapfile -t RESPONSES <<< "${OUTPUT}"            # <== >= Bash 4.x

# Using variables to make response types obvious.
# `:=` sets a default value of `<empty-string>`.
INIT_RESP="${RESPONSES[0]:=}"
LIST_RESP="${RESPONSES[1]:=}"

SECTION_DIV=$(printf "%80s" ' ' | tr ' ' '=')
MESSAGE_DIV=$(printf "%80s" ' ' | tr ' ' '-')


echo -e "${UVX_MCP_CMD[0]}"

# Pretty print the JSONRPC messages that were sent.
#echo -e "\nMESSAGES:\n${MESSAGES[*]}\n"
LAST_IDX=$(( "${#MESSAGES[@]}" - 1 ))
echo -e "\n${SECTION_DIV}\nMessages Sent:\n${SECTION_DIV}"
for midx in "${!MESSAGES[@]}"; do
  msg="${MESSAGES[$midx]}"
  method=$(echo "${msg}" | jq '.method')
  echo -e "\n${method//\"/}:\n"
  echo "${msg}" | jq '.'
  if (( midx < LAST_IDX )); then echo -e "\n${MESSAGE_DIV}"; fi
done

# Pretty print the JSONRPC messages that were received.
# Using multiple echo statements preserves jq's code highlights.
#echo -e "\nOUTPUT: ${OUTPUT}\n"
echo -e "\n${SECTION_DIV}\nMessages Received:\n${SECTION_DIV}"
echo -e "\ninitialize:\n"; echo "${INIT_RESP}" | jq '.'
echo -e "\n${MESSAGE_DIV}"
echo -e "\ntools/list:\n"; echo "${LIST_RESP}" | jq '.'

echo -e "\n${SECTION_DIV}\nTest Result:\n${SECTION_DIV}\n"

if [[ -n "$INIT_RESP" && -n "$LIST_RESP" ]]; then
  echo "✅ PASS: Server handled initialization and tools/list correctly."
else
  echo "❌ FAIL: Server did not respond correctly."
  exit 1
fi
