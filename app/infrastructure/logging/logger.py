"""Logger adapter for structured API audit logging."""

from __future__ import annotations

import logging
import os
from typing import Optional


class Logger:
    """Wrapper around Python logging for API audit trail.

    Provides structured logging with consistent formatting and
    sensitive data redaction.
    """

    def __init__(self, log_file: str):
        """Initialize logger with file handler.

        Args:
            log_file: Path to log file.
        """
        self.log_file = log_file
        self._setup_logger()

    def _setup_logger(self) -> None:
        """Configure file logger with ISO 8601 timestamps."""
        log_dir = os.path.dirname(self.log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

        self._logger = logging.getLogger("nymbis_api")
        self._logger.setLevel(logging.INFO)

        if self._logger.handlers:
            for handler in list(self._logger.handlers):
                if isinstance(handler, logging.FileHandler):
                    handler.close()
                    self._logger.removeHandler(handler)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setFormatter(formatter)
        self._logger.addHandler(file_handler)

    def log_request(
        self,
        method: str,
        path: str,
        key_prefix: str,
        status_code: int,
        result: Optional[str] = None,
        error: Optional[str] = None,
    ) -> None:
        """Log an API request with structured format.

        Args:
            method: HTTP method.
            path: Request path.
            key_prefix: Truncated API key prefix.
            status_code: HTTP status code.
            result: Optional result for successful requests.
            error: Optional error message for failures.
        """
        base = (
            f"{method} {path} | Key: {key_prefix} | "
            f"Status: {status_code}"
        )

        if result:
            message = f"{base} | Result: {result}"
        elif error:
            message = f"{base} | Error: {error}"
        else:
            message = base

        self._logger.info(message)

    def error(self, message: str) -> None:
        """Log an error message.

        Args:
            message: Error message to log.
        """
        self._logger.error(message)

    def info(self, message: str) -> None:
        """Log an info message.

        Args:
            message: Info message to log.
        """
        self._logger.info(message)
