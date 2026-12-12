# brute

_A brute, not a gent._

This is a simple agent harness.


## Project Goal

This is my Hello-World-meets-Linux-from-Scratch project for learning what makes agents and harnesses tick and where the boundaries between them lie.

I'm only adding features as I need them. There's still some essential functionality missing, but looping and tool use are usable.


## Functionality Available

* Agentic loop
* Uses OpenAI API
* Tool calls to python functions in brute source code:
    * list files
    * read files
    * write files
    * run bash commands
* STDIO MCP tools
* Speaks `gopass` for secret management


## Run brute

Get brutal by running the following in the project's root directory:

```sh
uv run brute
```
