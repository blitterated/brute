# Logger Swap

I need to rip out the StdErrLogger, any other logging using STDERR directly, and replace them with NativeLogger.
I'm using output from a search for the string "stderr".

```sh
rg stderr
```


## Task List

This task list is based on the output of `rg stderr`.


### Non-dependee Tasks

Swap in NativeLogger if applicable.


#### ❌ test_builtin_tools

```text
tests/unit_tests/test_builtin_tools.py
130:def test_run_command_stderr(user_always_says_yes):
131:    expected_cmd_stderr = "... --- ...   ... --- ..."
132:    found_cmd_stderr = btools.RunCommandTool().run_command(f"1>&2 echo \"{expected_cmd_stderr}\"")
133:    assert found_cmd_stderr == expected_cmd_stderr
```

Status: ❌ Won't Do.

* This is code testing `run_command()`'s output. It has nothing to do with logging.


#### ✅ Add native_logger fixture

✅ Add a `native_logger` fixture to `tests/conftest.py` that operates the same as the `stderr_logger` fixture.

```python
from brute.logging import NativeLogger
...
def native_logger() -> Loggable:
```

Status: ✅ Done.


#### ✅ test_tool_manager

```text
tests/unit_tests/test_tool_manager.py
13:from brute.logging import Loggable, StdErrLogger

112:# Quick-n-Dirty STDERR Logging                             #
115:def p_stderr(text: str) -> None:
116:    print(text, file=sys.stderr)
120:    p_stderr(f"tool_mgr id: {id(tool_mgr)}")
123:    p_stderr(f"tool count: {len(existing_tools)}")
126:        p_stderr(f"\t{et}")

221:        stderr_logger: StdErrLogger,
240:        tool_mgr = ToolManager(stderr_logger)
242:        mcp_mgr = McpServerManager(stack, test_mcp_cfg, stderr_logger)
```

Status: ✅ Done.

* ✅ Remove Quick-n-Dirty STDERR Logging. [112-26]
* ✅ Swap in NativeLogger in for StdErrLogger. [13, 221, 240, 242]


#### ✅ test_mcp_tools

```text
tests/unit_tests/test_mcp_tools.py
10:from brute.logging import StdErrLogger
22:async def test_mcp_stack(generate_mcp_test_config_file, stderr_logger):
28:        mcp_mgr = McpServerManager(stack, generate_mcp_test_config_file(mcp_server_name), stderr_logger)
31:        tool_mgr = ToolManager(stderr_logger)
42:async def test_mcp_stack_multiple_calls(generate_mcp_test_config_file, stderr_logger):
49:        mcp_mgr = McpServerManager(stack, generate_mcp_test_config_file(mcp_server_name), stderr_logger)
52:        tool_mgr = ToolManager(stderr_logger)
60:        stderr_logger.warning(f"\ntest_mcp_stack_multiple_calls(): found_reverse_response: {found_reverse_response}")
61:        stderr_logger.warning(f"test_mcp_stack_multiple_calls(): found_rot13_response:   {found_rot13_response}")
69:async def test_tools_property(generate_mcp_test_config_file, stderr_logger):
73:        mcp_mgr = McpServerManager(stack, generate_mcp_test_config_file(mcp_server_name), stderr_logger)
```

Status: ✅ Done.


#### ✅ stdio_mcp_test_server

```text
tests/unit_tests/stdio_mcp_test_server.py
102:        Basic logging to STDERR.
107:            sys.stderr.write(f"{ansi.fg.bright.yellow}[STDIO_TEST_MCP]: {msg}{ansi.reset}\n")
108:            sys.stderr.flush()
```

Status: ✅ Done.

* ✅ Rip out StdIoMcpTestServer's log() method that logs to STDERR. Nothing internal is currently using it.
* ✅ Remove enable_logging from StdIoMcpTestServer.


#### ❌ run_command


```text
src/brute/tools/builtins/run_command.py
56:        output = (result.stdout + result.stderr).strip() or f"(no output, exit code {result.returncode})"
```

Status: ❌ Won't Do.

* There's nothing to do here. STDERR usage isn't logging related. It's capturing STDERR from a subprocess.


### Pull StdErrLogger out

❌ Swap out StdErrLogger for NativeLogger in `src/brute/brute.py`.

```text
src/brute/brute.py
15:from .logging import StdErrLogger
20:LOG = StdErrLogger()
```

❌ Swap out StdErrLogger for NativeLogger in `src/brute/logging/__init__.py`.

```text
src/brute/logging/__init__.py
3:from .stderr_logger import StdErrLogger
```

✅ Just straight up remove this code at this point.

```text
tests/conftest.py
8:from brute.logging import StdErrLogger
12:def stderr_logger() -> Loggable:
14:    Create and return a logger that dumps to STDERR.
16:    return StdErrLogger()
```

❌ Pull StdErrLogger out of this repo into it's own and turn it into a package.
❌ Maybe pull the `ansi` module in as well.

```text
src/brute/logging/stderr_logger.py
7:class StdErrLogger(Loggable):
9:        print(message, file=sys.stderr)
```

Status: ✅ Done, for now.

* ❌ Swap out StdErrLogger for NativeLogger.
   * ❌ `src/brute/brute.py`
      * StdErrLogger is stored in the global `LOG` constant in `brute.py`. NativeLogger's constructor requires a `settings` instance. I'd rather convert the code in `brute.py` into a class first to avoid weird context juggling.
   * ❌ `src/brute/logging/__init__.py`
      * Can't remove this until I remove the code above.
* ❌ Pull StdErrLogger out of this repo into it's own and turn it into a package.
   * Code needs to pulled out of `brute.py` first.
   * ❌ Maybe pull the `ansi` module in as well.
      * `ansi` code is needed by `stdio_mcp_test_server` as well
* ✅ Remove StdErrLogger code from `tests/conftest.py`.


### ❌ Needs more investigation

```text
src/brute/secrets/api_key.py
40:        raise RuntimeError(f"gopass failed for '{settings.secrets.default_key_path}': {ex.stderr.strip()}") from ex
```

Status: ❌ Won't Do.

* There's nothing to do here. It's just capturing STDERR from an exception. No logging.




TODO:

* ✅ Move `load_settings()` from `brute.config.brute_settings.py` to `brute.config.config_loader.py`.
* ✅ Make imports in `brute.config.config_loader.py` explicit with `from ... import ...`.
* ✅ Move `_load_settings_from_config_file()` and `_locate_project_root_folder()` from `brute.py` to `brute.config.config_loader.py`.
* ✅ Move `mcp_server_config` loading code from `brute.py::launch_user_loop()` to `brute.config.config_loader`.
* ✅ Remove "root" and "ROOT" references in logging names.
* ✅ Refactor Python logging configuration code into a config file.
   * ✅ Bumped up this task b/c `brute_logging::get_brute_logger()` takes `BruteSettings` as an argument.
      * ✅ It'd be better if the configuration was done once at startup.
      * ✅ Seems possible with `loadDict()`, but not with discrete code configuration.
* ✅ Swap in Python's `logging` module for StdErrLogger and NativeLogger.
   * ✅ Remove logger parameters from functions, methods, and constructors
      * ✅ Remove StdErrLogger and NativeLogger parameters.
      * ✅ Python's built in `logging` module makes the logger globally available with `import logging`.
   * ✅ `src/brute/brute.py`
      * ✅ StdErrLogger is stored in the global `LOG` constant in `brute.py`.
      * ✅ NativeLogger's constructor requires a `settings` instance.
      * ✅ I'd rather convert the code in `brute.py` into a class first to avoid weird context juggling.
   * ✅ `src/brute/logging/__init__.py`
      * ✅ Can't remove this until I remove the code above.
* ✅ Pull StdErrLogger out of this repo and into it's own.
   * ✅ Code needs to pulled out of `brute.py` first.
   * ✅ Maybe pull the `ansi` module in as well.
      * ✅ `ansi` code is needed by `stdio_mcp_test_server` as well
   * ✅ __UPDATE:__ Repo created and code copied over. Just needs to be removed from brute.
* 🚧 Pull StdIoMcpTestServer out of this repo and into it's own.
   * __UPDATE:__ Repo created and code copied over. Just needs to be removed from brute.
* 🚧 Figure out why `test_mcp_tools.py` log messages are no longer showing.
   * 🚧 Centralize debug logging to Python's logging and directly to STDERR for comparison.
* Enable async logging using QueueHandler and QueueListener.
* Convert `brute.py` from a script to a class.
   * brute needs to manage a bespoke logger instance, but that's not necessary with Python's `logging` module.





src/brute/tools/mcp/mcp_server_manager.py
27:        print(f"McpServerManager: init(): _mcp_server_config(): mcp_srvr_cfgs: >=>{self._mcp_server_config}<=<", file=sys.stderr) # DEBUG
37:        print(f"McpServerManager: tools: _mcp_tools: >=>{self._mcp_tools}<=<", file=sys.stderr) # DEBUG

src/brute/config/config_loader.py
78:    print(f"config_loader: load_mcp_server_config_settings_from_file(): mcp_srvr_cfgs: >=>{mcp_srvr_cfgs}<=<", file=sys.stderr) # DEBUG

src/brute/brute.py
98:        print(f"brute_loops: launch_user_loop(): mcp_srvr_cfgs: >=>{mcp_srvr_cfgs}<=<", file=sys.stderr) # DEBUG

tests/unit_tests/test_tool_manager.py
219:        print(f"test_load_tools_with_mcp: found_tools: length: {len(found_tools)}", file=sys.stderr) # DEBUG
220:        print(f"test_load_tools_with_mcp: found_tools:\n{found_tools}", file=sys.stderr) # DEBUG

tests/unit_tests/test_mcp_tools.py
34:        print(debug_msg, file=sys.stderr) # DEBUG
73:        print(debug_msg, file=sys.stderr) # DEBUG
77:        print(debug_msg, file=sys.stderr) # DEBUG

tests/unit_tests/conftest.py
69:        print(debug_msg, file=sys.stderr) # DEBUG
