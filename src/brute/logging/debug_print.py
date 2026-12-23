import logging
import sys

from .brute_logging import get_brute_logger


LOGGER_AQUIRED: bool = False
LOGGER: logging.Logger

RAW_LOG_TAG   = "[_RAW_]"
BRUTE_LOG_TAG = "[BRUTE]"


def stderr_print(text: str):
    print(text, file=sys.stderr)


def acquire_logger():
    global LOGGER, LOGGER_AQUIRED

    if(not LOGGER_AQUIRED):
        stderr_print(f"{RAW_LOG_TAG}: acquire_logger(): Acquiring Logger") # DEBUG
        LOGGER = get_brute_logger()
        LOGGER_AQUIRED = True
        stderr_print(f"{RAW_LOG_TAG}: acquire_logger(): Logger acquired: {LOGGER.__class__.__name__}") # DEBUG


def dbugp(debug_msg: str):
    acquire_logger()
    stderr_print(f"{RAW_LOG_TAG}: {debug_msg}")
    LOGGER.debug(f"{BRUTE_LOG_TAG}: {debug_msg}")


def dump_logger_details(logger: logging.Logger):
    stderr_print(f"{RAW_LOG_TAG}: dbug_logging(): {logger.name} Logger:")
    stderr_print(f"{RAW_LOG_TAG}:     Level: {logging.getLevelName(logger.level)}")
    for hndlr in logger.handlers:
        stderr_print(f"{RAW_LOG_TAG}:     Handler: {hndlr}")
        stderr_print(f"{RAW_LOG_TAG}:     Formatter: {hndlr.formatter._fmt if hndlr.formatter else None}")

def dump_all_loggers():
    """
    List all running Python logging.Loggers.
    """
    all_loggers = [f"{name}: {lggr}" for name, lggr in logging.root.manager.loggerDict.items()]
    stderr_print(f"{RAW_LOG_TAG}: dump_all_loggers(): All Loggers:\n\t{"\n\t".join(all_loggers)}")


def dbug_logging():
    if(not LOGGER_AQUIRED):
        stderr_print(f"{RAW_LOG_TAG}: dbug_logging(): ERROR: Logger not yet acquired.")
        return

    # Object ID of brute logger
    stderr_print(f"{RAW_LOG_TAG}: dbug_logging(): Logger ID: {id(LOGGER)}")

    # List all named loggers
    dump_all_loggers()

    # Inspect root logger details
    dump_logger_details(logging.root)

    # Inspect LOGGER logger details
    dump_logger_details(LOGGER)
