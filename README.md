# brute

_A brute, not a gent._

This is a simple agent harness.


## Project Goal

This is my Hello-World-meets-Linux-from-Scratch project for learning what makes agents and harnesses tick and where the boundaries between them lie.

I'm only adding features as I need them. There's still some essential functionality missing, but looping and tool use are usable.


## Functionality Available

* Tool calls to built in python functions:
    * list files
    * read files
    * write files
    * run bash commands
* STDIO MCP tools
* Uses OpenAI Client API
* Speaks `gopass` for secret management
* Logging with Python `logging` module
* TOML configuration


## Run brute

Get brutalized by running the following in the project's root directory:

```sh
uv run brute
```
