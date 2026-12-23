import logging
import logging.config
import sys


BRUTE_LOGGER_NAME   = "BruteLogger"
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
            "handlers": ["file", "console"],
            "propagate": False,
        },
    },
}


def configure_logging():
    """
    Configure the Python logging module for brute.
    """
    logging.config.dictConfig(DEFAULT_LOGGING_CONFIG)
    LOGGING_CONFIGURED = True


def get_brute_logger() -> logging.Logger:
    """
    Returns a reference to the brute logger instance.
    """
    if not LOGGING_CONFIGURED:
        configure_logging()

    return logging.getLogger(BRUTE_LOGGER_NAME)
