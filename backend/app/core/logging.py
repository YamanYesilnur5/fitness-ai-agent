"""Logging infrastructure module for the Fitness AI Agent.

This module handles the configuration of structured logging, supporting JSON
formatting for production environments and clean, readable text output for
local development, using only standard library logging capabilities.
"""

import json
import logging
import sys
from typing import Any

from app.config.settings import Settings


class StructuredJsonFormatter(logging.Formatter):
    """Custom logging formatter that outputs JSON-serialized log records."""

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record as a JSON string.

        Args:
            record: The log record to format.

        Returns:
            A JSON-serialized string representation of the log record.
        """
        log_record: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "filename": record.filename,
            "lineno": record.lineno,
        }

        # Include traceback details if an exception occurred
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        # Include additional extra attributes if present
        extra = getattr(record, "extra", None)
        if isinstance(extra, dict):
            for key, val in extra.items():
                if key not in log_record:
                    log_record[key] = val

        return json.dumps(log_record)


class TextFormatter(logging.Formatter):
    """Custom logging formatter that outputs clean text representation for local development."""

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record as a structured, human-readable text line.

        Args:
            record: The log record to format.

        Returns:
            A clean formatted string of the log record.
        """
        log_time = self.formatTime(record, "%Y-%m-%d %H:%M:%S")
        log_line = (
            f"{log_time} [{record.levelname:<8}] "
            f"{record.name}:{record.lineno} - {record.getMessage()}"
        )

        if record.exc_info:
            log_line += f"\n{self.formatException(record.exc_info)}"

        return log_line


def setup_logging(settings_obj: Settings) -> None:
    """Initialize application-wide logging configuration.

    Configures the root logger to use either JSON output for production
    or text output for local development. Ensures that third-party logs
    (uvicorn, fastapi) propagate through the custom configuration.

    Args:
        settings_obj: Centralized application settings instance.
    """
    root_logger = logging.getLogger()

    # Clear any existing root handlers to avoid duplication
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Set up console stream handler
    stream_handler = logging.StreamHandler(sys.stdout)

    # Select formatter based on the environment setting
    if settings_obj.environment == "production":
        formatter: logging.Formatter = StructuredJsonFormatter()
    else:
        formatter = TextFormatter()

    stream_handler.setFormatter(formatter)
    root_logger.addHandler(stream_handler)

    # Set root log level
    log_level = getattr(logging, settings_obj.log_level.upper(), logging.INFO)
    root_logger.setLevel(log_level)

    # Configure uvicorn and fastapi loggers to propagate to the root logger
    # and clear their custom handlers to avoid double logging.
    third_party_loggers = ["uvicorn", "uvicorn.access", "uvicorn.error", "fastapi"]
    for logger_name in third_party_loggers:
        logger = logging.getLogger(logger_name)
        logger.handlers = []
        logger.propagate = True
