import sys # DEBUG

import logging

from .loggable import Loggable
from brute.config import BruteSettings

BRUTE_ROOT_LOGGER_NAME = "BruteRootLogger"

class NativeLogger(Loggable):
    def __init__(self, settings: BruteSettings):
        stream_format  = logging.Formatter("%(asctime)s: %(name)s: %(levelname)s: %(message)s:")
        stream_handler = logging.StreamHandler()

        log_level      = self._get_log_level_by_name(settings.logging.level)
        stream_handler.setLevel(log_level)

        self._log: logging.Logger = logging.getLogger(BRUTE_ROOT_LOGGER_NAME)
        self._log.addHandler(stream_handler)


    def _get_log_level_by_name(self, log_level_name: str) -> int:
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
                raise ValueError(f"Unrecognized log level: {log_level_name}. Valid values: debug, info, warning, error, or critical.")


    def log(self, message: str) -> None:
        print(f"NativeLogger: log(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self.info(message)

    def debug(self, message: str) -> None:
        print(f"NativeLogger: debug(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self._log.debug(message)

    def info(self, message: str) -> None:
        print(f"NativeLogger: info(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self._log.info(message)

    def warning(self, message: str) -> None:
        print(f"NativeLogger: warning(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self._log.warning(message)

    def error(self, message: str) -> None:
        print(f"NativeLogger: error(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self._log.error(message)

    def critical(self, message: str) -> None:
        print(f"NativeLogger: critical(): >=>{message}<=<", file=sys.stderr) # DEBUG
        self._log.critical(message)
