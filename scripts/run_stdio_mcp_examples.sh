#!/opt/homebrew/bin/bash

set -euo pipefail


# ANSI style codes.
ansi_orange="\e[33m"
ansi_cyan="\e[96m"
ansi_red="\e[91m"
ansi_reset="\e[0m"


# Echo to STDERR to prevent any potential MCP server communication corruption.
errcho() {
  local msg=("$@")
  echo -e "${ansi_orange}${msg[*]}${ansi_reset}" >&2
}


# Create named pipes for STDIO redirection.
errcho "Creating named pipes."
mcp_stdin="/tmp/mcp_stdin"
mcp_stdout="/tmp/mcp_stdout"
mcp_stderr="/tmp/mcp_stderr"
mkfifo "$mcp_stdin" "$mcp_stdout" "$mcp_stderr"

#ls /tmp/mcp_*

errcho "Creating read/write file descriptors for named pipes."
exec 3<>"${mcp_stdin}"
exec 4<>"${mcp_stdout}"
exec 5<>"${mcp_stderr}"


# Clean up named pipes and file descriptors on script exit.
clean_pipes() {
  rm -f "$mcp_stdin" "$mcp_stdout" "$mcp_stderr"
  exec 3>&-
  exec 4>&-
  exec 5>&-
}
trap clean_pipes EXIT


# Loop over a named pipe and dump it to STDERR with ANSI styling.
#
# This function runs as a background process. Note its body delimiters.
# They're "(...)", not "{...}".
piper() {
  local pipe="$1"

  while true
  do
    # Exit loop if the named pipe is gone.
    if [[ ! -p "${pipe}" ]]; then break; fi

    # Write pipe content to STDERR with ANSI styling.
    if read -r line <"${pipe}"; then
      echo -e "${ansi_cyan}${line}${ansi_reset}" >&2
    fi
  done

  errcho "The piper is down!"
}


# Start STDOUT and STDERR readers in the background.
#errcho "Starting background named pipe readers."
#piper "${mcp_stdout}" "${ansi_cyan}" &
#piper "${mcp_stderr}" "${ansi_red}" &


# Launch MCP server in subprocess and redirect STDIO streams.
errcho "Launching \"fetch\" MCP server."
uvx "mcp-server-fetch" <"${mcp_stdin}" >"${mcp_stdout}" 2>"${mcp_stderr}" &


# Request initialization.
errcho "Initializing \"fetch\" MCP server."
initialize_request='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"uvx_mcp_test","version":"1.0"}}}'
echo "${initialize_request}" > mcp_stdin
piper "${mcp_stdout}" "${ansi_cyan}"
piper "${mcp_stderr}" "${ansi_red}"


# Send request with notification of initialization.
# Some servers require this before exposing tools and resources.
errcho "Sending notification of initializatiion to \"fetch\" MCP server."
notification_request='{"jsonrpc":"2.0","method":"notifications/initialized"}'
echo "${notification_request}" > mcp_stdin


# Request tool listing.
errcho "Requesting tools list from \"fetch\" MCP server."
tools_list_request='{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
echo "${tools_list_request}" > mcp_stdin


# Test specific tool calls.
fetch_tool="fetch"

errcho "Fetching weather from weather.com."
fetch_tool_call_request_params_1="{\"url\": \"https://weather.com/weather/today/l/USFL0292:1:US\"}"
fetch_tool_call_request_1="{\"jsonrpc\":\"2.0\",\"id\":3},\"method\":\"tools/call\",\"params\":{\"name\":\"${fetch_tool}\",\"arguments\":${fetch_tool_call_request_params_1}}"
echo "${fetch_tool_call_request_1}" > mcp_stdin

errcho "Fetching weather from accuweather.com."
fetch_tool_call_request_params_2="{\"url\": \"https://www.accuweather.com/en/us/fort-lauderdale-fl/33301/current-weather/348162\"}"
fetch_tool_call_request_2="{\"jsonrpc\":\"2.0\",\"id\":4},\"method\":\"tools/call\",\"params\":{\"name\":\"${fetch_tool}\",\"arguments\":${fetch_tool_call_request_params_2}}}"
echo "${fetch_tool_call_request_2}" > mcp_stdin
