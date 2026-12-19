import logging
import logging.config
import sys

from brute.config import BruteSettings


BRUTE_LOGGER_NAME   = "BruteRootLogger"
BRUTE_LOG_FILE_NAME = "brute.log"
LOGGING_CONFIGURED  = False


DEFAULT_LOGGING_CONFIG = {
    "version": 1,
    "formatters": {
        "default": {
            "format": "%(asctime)s: %(name)s: %(levelname)s: %(message)s:",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": BRUTE_LOG_FILE_NAME,
            "formatter": "default",
        },
    },
    "loggers": {
        BRUTE_LOGGER_NAME: {
            "level": "DEBUG",
            "handlers": ["file"],
            "propagate": False,
        },
    },
}


def configure_logging():
    logging.config.dictConfig(DEFAULT_LOGGING_CONFIG)
    LOGGING_CONFIGURED = True


def get_brute_logger() -> logging.Logger:
    if not LOGGING_CONFIGURED:
        configure_logging()

    return logging.getLogger(BRUTE_LOGGER_NAME)
