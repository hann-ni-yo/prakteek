import logging
import os
import sys
import time
from dataclasses import dataclass
from typing import TextIO

from singleton_decorator import singleton


@dataclass(frozen=True)
class LoggingConstants:
    TRACE: int = logging.DEBUG - 5
    TRACE_NAME: str = "TRACE"


class Log:
    def __init__(self, name: str):
        self.logger = LoggingConfig().get_logger(name)
        self.logger.setLevel(self._get_log_level())

    def trace(self, message, *args, **kwargs) -> None:
        self.logger.log(LoggingConstants.TRACE, message, *args, **kwargs)

    def debug(self, message, *args, **kwargs) -> None:
        self.logger.debug(message, *args, **kwargs)

    def info(self, message, *args, **kwargs) -> None:
        self.logger.info(message, *args, **kwargs)

    def warning(self, message, *args, **kwargs) -> None:
        self.logger.warning(message, *args, **kwargs)

    def error(self, message, *args, **kwargs) -> None:
        self.logger.error(message, *args, **kwargs)

    @staticmethod
    def _get_log_level() -> int:
        level = os.environ.get("LOGLEVEL", logging.getLevelName(logging.INFO))
        levels = {
            LoggingConstants.TRACE_NAME: LoggingConstants.TRACE,
            logging.getLevelName(logging.DEBUG): logging.DEBUG,
            logging.getLevelName(logging.INFO): logging.INFO,
            logging.getLevelName(logging.WARNING): logging.WARNING,
            logging.getLevelName(logging.ERROR): logging.ERROR,
        }
        return levels.get(level, logging.INFO)


@singleton
class LoggingConfig:
    def __init__(self):
        self._add_trace_level()

        stdout_handler = self._get_handler(sys.stdout)
        stderr_handler = self._get_handler(sys.stderr)

        root_logger = logging.getLogger()
        root_logger.handlers = [stdout_handler, stderr_handler]

    @staticmethod
    def _add_trace_level() -> None:
        logging.addLevelName(LoggingConstants.TRACE, LoggingConstants.TRACE_NAME)

    @staticmethod
    def _get_handler(std_in_out: TextIO):
        formatter = logging.Formatter("%(asctime)s.%(msecs)03dZ %(levelname)s %(name)s - %(message)s")
        formatter.datefmt = "%Y-%m-%d %H:%M:%S"
        formatter.converter = time.gmtime

        handler = logging.StreamHandler(std_in_out)
        handler.setLevel(logging.DEBUG if std_in_out == sys.stdout else logging.ERROR)
        handler.setFormatter(formatter)

        return handler

    @staticmethod
    def get_logger(name: str):
        return logging.getLogger(name)
