import logging
import sys

from brute.config import BruteSettings


BRUTE_ROOT_LOGGER_NAME = "BruteRootLogger"


def _get_log_level_by_name(log_level_name: str) -> int:
    match log_level_name:
        case "debug":
            return logging.DEBUG
        case "info":
            return logging.INFO
        case "warning":
            return logging.WARNING
        case "error":
            return logging.ERROR
        case "critical":
            return logging.CRITICAL
        case _:
            warning_msg = "\n".join((
                f"brute_logging.py:: _get_log_level_by_name: Unrecognized log level: {log_level_name}.",
                "Valid values: debug, info, warning, error, or critical.",
                "Defaulting to DEBUG.",
            ))
            print(warning_msg, file=sys.stderr)
            return logging.DEBUG


def get_root_logger(settings: BruteSettings) -> logging.Logger:
    stream_handler = logging.StreamHandler()

    log_level = _get_log_level_by_name(settings.logging.level)
    stream_handler.setLevel(log_level)

    formatter = logging.Formatter("%(asctime)s: %(name)s: %(levelname)s: %(message)s:")
    stream_handler.setFormatter(formatter)

    brute_logger = logging.getLogger(BRUTE_ROOT_LOGGER_NAME)
    brute_logger.addHandler(stream_handler)

    return brute_logger
