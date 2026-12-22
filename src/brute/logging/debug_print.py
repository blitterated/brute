import logging
import sys

from ..logging import get_brute_logger


LOGGER_AQUIRED: bool = False
LOGGER: logging.Logger


def dbugp(debug_msg: str):
    global LOGGER, LOGGER_AQUIRED

    if(not LOGGER_AQUIRED):
        LOGGER = get_brute_logger()
        LOGGER_AQUIRED = True

    print(f"[RAWLOG]: {debug_msg}", file=sys.stderr)
    LOGGER.debug(f"[BRUTEL]: {debug_msg}")
