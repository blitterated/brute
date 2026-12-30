### Add Commands to brute

Add the following slash commands to brute:

| Command                 | Description                                 |
| ----------------------- | ------------------------------------------- |
| `/memory`               | Show contents of current session's context. |
| `/models`               | List AI models available in config.         |
| `/model <name>`         | Switch to another model.                    |
| `/schema <tool_name>`   | Show JSON schema for a given tool.          |
| `/tools`                | List available tools                        |
| `/quit`                 | Quit the session.                           |


## Chain of Responsibility

### Why

While detecting a user input that starts with a slash, "`/`", with an `if` statement in the agent
loop is easy, I don't think it's the cleanest approach. I can order the parsing of the user input
using Chain of Responsibility. 

Now, I'm not one to jump on using a pattern when it's not needed. In this case, it's really not
beyond just being better design. `if`s invite more `if`s. That's not enough to warrant implementing
Chain of Responsibility *now*.

However, the thought experiment required me to rethink how to handle the agent loop in `brute.py`.
The `AgentLoopHandler` needs to run last in the chain because it simply forwards whatever the user
entered as a prompt to the model. This means the `SlashCommandHandler` needs to run before the
`AgentLoopHandler` so we don't send our slash commands to the model. Those are strictly for the
harness.

The original name I had for `AgentLoopHandler` was `AgentPromptHandler`. This was before I realized
that I would need to pull the agent loop code out of `brute.py` or start passing function references
around. I'm opting for the former because it leads me in another direction I want to head in:
separation of the CLI code and the agentic loop implementation.


### Object Model

Here's how things should look when I'm done.

```text
               ┌──────────────────────┐
               │                      │
               │   UserInputHandler   │
           ┌──►│      (Protocol)      │◄──┐
           │   │                      │   │
           │   └──────────────────────┘   │
           │                              │
           │                              │
           │                              │
┌──────────────────────┐      ┌──────────────────────┐
│                      │      │                      │
│ SlashCommandHandler  │      │   AgentLoopHandler   │
│                      │      │                      │
│                      │      │                      │
└──────────┬───────────┘      └───────────┬──────────┘
           │                              │
           │                              │
           │                              │
┌──────────▼───────────┐      ┌───────────▼──────────┐
│                      │      │                      │
│     SlashCommand     │      │        Agent         │
│      (Protocol)      │      │                      │
│                      │      │                      │
└──────────────────────┘      └──────────────────────┘
```

This diagram shows where this new functionality will live:


```text
brute
├── agent
│   └── agent.py
├── brute.py
├── cli
│   ├── agent_loop_handler.py
│   ├── slash_command_handler.py
│   └── user_input_handler.py
└── commands
    ├── slash_command.py
    ├── command_1.py
    ├── command_2.py
    └── command_n.py
```


### Stories

#### Initial refactoring

##### Move `run_agent_loop()` into `Agent` class

* Create `agent/__init__.py`
* Create `agent/agent.py`


##### Move `launch_user_loop()` and `run_user_loop()` into `CLI` class

* Create `cli/__init__.py`
* Create `cli/cli.py`




