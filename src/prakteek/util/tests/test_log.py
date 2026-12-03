import logging
from unittest.mock import Mock

import pytest

from prakteek.util.log import Log


@pytest.fixture(autouse=True)
def trace_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(logging, "TRACE", logging.DEBUG - 5, raising=False)
    logging.addLevelName(logging.DEBUG - 5, "TRACE")


@pytest.mark.parametrize(
    ("level", "expected_level"),
    [
        ("TRACE", logging.DEBUG - 5),
        ("DEBUG", logging.DEBUG),
        ("INFO", logging.INFO),
        ("WARNING", logging.WARNING),
        ("ERROR", logging.ERROR),
        ("INVALID", logging.INFO),
    ],
)
def test_get_log_level(monkeypatch: pytest.MonkeyPatch, level: str, expected_level: int) -> None:
    monkeypatch.setenv("LOGLEVEL", level)

    assert Log._get_log_level() == expected_level


@pytest.mark.parametrize(
    ("method", "logger_method", "args"),
    [
        ("trace", "log", (logging.DEBUG - 5, "message")),
        ("debug", "debug", ("message",)),
        ("info", "info", ("message",)),
        ("warning", "warning", ("message",)),
        ("error", "error", ("message",)),
    ],
)
def test_log_methods_forward_to_logger(method: str, logger_method: str, args: tuple) -> None:
    log = object.__new__(Log)
    log.logger = Mock()

    getattr(log, method)("message")

    getattr(log.logger, logger_method).assert_called_once_with(*args)
