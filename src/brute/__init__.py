import brute.model_client as client
import brute.tools as tools
import brute.config as config

#MODEL = "Llama-3.2-3B-Instruct-8bit"
#MODEL = "Qwen2.5-Coder-7B-Instruct-MLX-8bit"
MODEL = "Qwen3.5-9B-MLX-8bit"
#MODEL = "Qwen3.8-27B-8bit"


SYSTEM_PROMPT = """
You are a coding agent running in the user's terminal.
You can list files, read files, write files, and run shell commands.
Use your tools to complete the user's task, then briefly summarize what you did.
The working directory is the folder the user launched you from.
"""
