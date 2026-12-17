import sys # DEBUG

import logging

import brute.logging as brute_logging

from .loggable import Loggable
from brute.config import BruteSettings


class NativeLogger(Loggable):
    def __init__(self, settings: BruteSettings):
        brute_root_logger = brute_logging.get_root_logger(settings)
        self._log: logging.Logger = brute_root_logger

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
