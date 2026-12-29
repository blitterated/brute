# Brute TODO

## Epics

* MCP
* Convert from Modular/Procedural/Structured programming to OO
* Configuration
* Python logging
* Commands
* Agent workspace
* Agent memory
* Separate CLI from the rest of brute logic


### MCP

* ✅ Fix MCP tool calls from brute


### Objectify Modules

* ✅ brute
   * ✅ Make brute work after objectification
      * ✅ Fix tool args
      * ✅ Fix ToolManager tool loading from McpServerManager
      * ✅ Fix McpServerManager.tools test
         * ✅ Code works
         * ✅ Test is broken
         * ❌ Needs custom schema?
* ❌ Secrets
* ❌ API Client
* ✅ StdIoMcpTestServer


### Configuration

* ✅ Add Config module
   * ✅ Everything already in brute
   * ✅ MCP servers
      * ✅ Remove from McpServerManager Moved to mcp_servers.json


### Logging

* See `logger_swap.md`


### Commands

* Add Commands
   * `/memory` - Show contents of current session's conversation.
   * `/models` - List AI models available in config.
   * `/model <name>` - Switch to another model.
   * `/schema <tool_name>` - Show JSON schema for a given tool.
   * `/tools` - List available tools
   * `/quit` - Quit the session.

See `add_commands.md`


## Backlog

* MCP
   * Resources
   * Prompts
   * Paging
* Configuration
   * Secret manager
   * Models
* Add model specific tool call detection
* Add other secret management providers
* Harness2
