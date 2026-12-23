import json
import logging
import sys

from .brute_logging import get_brute_logger


LOGGER_AQUIRED: bool = False
LOGGER: logging.Logger

RAW_LOG_TAG   = "[_RAW_]"
BRUTE_LOG_TAG = "[BRUTE]"


def stderr_print(text: str):
    """
    It just prints out text to STDERR.
    """
    print(f"{RAW_LOG_TAG}: {text}", file=sys.stderr)


def _stderr_print(text: str):
    """
    An internal STDERR print method that adds an extra tag denoting this file.
    """
    stderr_print(f"debug_logging: {text}")


def acquire_logger():
    """
    Ensure that this module's `LOGGER` is populated with a `logging.Logger` instance.
    """
    global LOGGER, LOGGER_AQUIRED

    if(not LOGGER_AQUIRED):
        _stderr_print("Acquiring Logger") # DEBUG
        LOGGER = get_brute_logger()
        LOGGER_AQUIRED = True
        _stderr_print(f"Logger acquired: {LOGGER.__class__.__name__}") # DEBUG


def dbugp(debug_msg: str):
    """
    Logs the same message twice.

    Once to a `logging.Logger` instance.
    And once directly to STDERR.
    Each gets its own separate leading tag.
    """
    acquire_logger()
    stderr_print(f"{debug_msg}")
    LOGGER.debug(f"{BRUTE_LOG_TAG}: {debug_msg}")


def dbugp_json(a_dict: dict):
    json_lines = json.dumps(a_dict, indent=4).split("\n")
    for line in json_lines:
        #dbugp(f"    {line}")
        dbugp(line)


def dump_logger_details(logger: logging.Logger):
    """
    Dumps name, level, handlers, and formatters for a given logging.Logger.
    """
    _stderr_print(f"{logger.name} Logger:")
    _stderr_print(f"    Level:     {logging.getLevelName(logger.level)}")
    for hndlr in logger.handlers:
        _stderr_print(f"    Handler:   {hndlr}")
        _stderr_print(f"    Formatter: {hndlr.formatter._fmt if hndlr.formatter else None}")


def dump_all_loggers():
    """
    List all running Python logging.Loggers.
    """
    all_loggers = logging.root.manager.loggerDict
    max_key_size = len(max(all_loggers, key=len))

    _stderr_print("All Loggers:")
    for idx, name in enumerate(all_loggers.keys(), start=1):
        padded    = f"{name:<{max_key_size}}"
        _stderr_print(f"    {idx:>3}. {padded} {all_loggers[name]}")


def dbug_logging():
    """
    A smorgasbord of Python `logging` debug information.
    """
    if(not LOGGER_AQUIRED):
        _stderr_print("ERROR: Logger not yet acquired.")
        return

    # Object ID of brute logger
    _stderr_print(f"Logger ID: {id(LOGGER)}")

    # List all named loggers
    dump_all_loggers()

    # Inspect root logger details
    dump_logger_details(logging.root)

    # Inspect LOGGER logger details
    dump_logger_details(LOGGER)
