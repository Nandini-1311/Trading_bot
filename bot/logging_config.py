"""Logging configuration for the trading bot."""

from __future__ import annotations

import logging
from pathlib import Path


LOG_FILE_PATH = Path(__file__).resolve().parent.parent / "logs" / "app.log"


def configure_logging() -> logging.Logger:
    """Configure application logging and return the root logger."""
    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )

    has_file_handler = any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename) == LOG_FILE_PATH
        for handler in logger.handlers
    )
    has_stream_handler = any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in logger.handlers
    )

    if not has_file_handler:
        file_handler = logging.FileHandler(LOG_FILE_PATH, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    if not has_stream_handler:
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.INFO)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    logger.propagate = False

    return logger
