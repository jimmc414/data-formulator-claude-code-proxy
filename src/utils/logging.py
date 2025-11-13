"""
Structured logging for Claude Code as Data Formulator Proxy.

This module provides structured logging using structlog with support for:
- JSON format for production (machine-parseable)
- Console format for development (human-readable with colors)
- Context binding (request_id, session_id, trace_id, component)
- Sensitive data censoring (API keys, passwords)
- Async-safe file rotation
- Integration with Python stdlib logging

Example usage:
    from src.utils.logging import setup_logging, get_logger
    from src.utils.config import get_config

    # Setup (call once at application startup)
    setup_logging(get_config().logging)

    # Get a logger for a component
    log = get_logger("conversation_manager")

    # Log with structured data
    log.info("request_received", request_id="abc123", user_id="user456")

    # Bind context for all subsequent logs
    bind_context(session_id="sess789", trace_id="trace-xyz")
    log.info("processing_started")  # Automatically includes session_id and trace_id
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import structlog
from structlog.types import EventDict, Processor

from src.utils.config import LoggingConfig


def add_timestamp(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Add ISO 8601 timestamp with timezone to log record.

    Args:
        logger: Logger instance
        method_name: Name of the method called (info, warning, etc.)
        event_dict: Log event dictionary

    Returns:
        Updated event dictionary with timestamp
    """
    from datetime import datetime, timezone

    event_dict["timestamp"] = datetime.now(timezone.utc).isoformat()
    return event_dict


def add_log_level(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Add log level to event dictionary.

    Args:
        logger: Logger instance
        method_name: Name of the method called
        event_dict: Log event dictionary

    Returns:
        Updated event dictionary with level
    """
    if method_name == "warn":
        method_name = "warning"

    event_dict["level"] = method_name
    return event_dict


def censor_sensitive_data(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Censor sensitive data like API keys and passwords from logs.

    Replaces values for keys containing 'key', 'password', 'token',
    'secret', 'auth' with '***REDACTED***'.

    Args:
        logger: Logger instance
        method_name: Name of the method called
        event_dict: Log event dictionary

    Returns:
        Updated event dictionary with censored sensitive data
    """
    sensitive_keywords = {"key", "password", "token", "secret", "auth", "credential"}

    def censor_dict(d: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively censor sensitive data in dictionary."""
        result = {}
        for key, value in d.items():
            key_lower = key.lower()
            # Check if key contains sensitive keywords
            is_sensitive = any(keyword in key_lower for keyword in sensitive_keywords)

            if is_sensitive and isinstance(value, str):
                result[key] = "***REDACTED***"
            elif isinstance(value, dict):
                result[key] = censor_dict(value)
            elif isinstance(value, list):
                result[key] = [
                    censor_dict(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                result[key] = value
        return result

    # Create a copy to avoid modifying original
    censored = censor_dict(event_dict.copy())
    return censored


def format_exception(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Format exception information for logging.

    Adds 'error_type', 'error_message', and 'stack_trace' fields
    if an exception is present.

    Args:
        logger: Logger instance
        method_name: Name of the method called
        event_dict: Log event dictionary

    Returns:
        Updated event dictionary with formatted exception info
    """
    exc_info = event_dict.pop("exc_info", None)

    if exc_info:
        if not isinstance(exc_info, tuple):
            exc_info = sys.exc_info()

        if exc_info and exc_info[0] is not None:
            import traceback

            event_dict["error_type"] = exc_info[0].__name__
            event_dict["error_message"] = str(exc_info[1])
            event_dict["stack_trace"] = "".join(
                traceback.format_exception(*exc_info)
            ).strip()

    return event_dict


class RotatingFileHandler:
    """Async-safe file handler with size-based rotation.

    Rotates log files when they exceed max_size_mb. Keeps the current
    log file and rotates old files with numeric suffixes (.1, .2, etc.).

    Args:
        filename: Path to log file
        max_bytes: Maximum file size in bytes before rotation
        backup_count: Number of backup files to keep (default 5)
    """

    def __init__(
        self, filename: str, max_bytes: int, backup_count: int = 5
    ) -> None:
        self.filename = Path(filename)
        self.max_bytes = max_bytes
        self.backup_count = backup_count

        # Create parent directory if it doesn't exist
        self.filename.parent.mkdir(parents=True, exist_ok=True, mode=0o750)

        # Create file if it doesn't exist
        if not self.filename.exists():
            self.filename.touch(mode=0o640)

    def should_rotate(self) -> bool:
        """Check if file should be rotated based on size.

        Returns:
            True if file size exceeds max_bytes
        """
        if not self.filename.exists():
            return False

        return self.filename.stat().st_size >= self.max_bytes

    def rotate(self) -> None:
        """Rotate log files.

        Renames current log to .1, shifts older logs (.1 -> .2, etc.),
        and removes oldest if exceeds backup_count.
        """
        if not self.filename.exists():
            return

        # Remove oldest backup if at limit
        oldest = self.filename.with_suffix(f"{self.filename.suffix}.{self.backup_count}")
        if oldest.exists():
            oldest.unlink()

        # Shift existing backups
        for i in range(self.backup_count - 1, 0, -1):
            old_path = self.filename.with_suffix(f"{self.filename.suffix}.{i}")
            new_path = self.filename.with_suffix(f"{self.filename.suffix}.{i + 1}")

            if old_path.exists():
                old_path.rename(new_path)

        # Rotate current file to .1
        if self.filename.exists():
            backup_path = self.filename.with_suffix(f"{self.filename.suffix}.1")
            self.filename.rename(backup_path)

        # Create new empty file
        self.filename.touch(mode=0o640)

    def write(self, message: str) -> None:
        """Write message to log file with automatic rotation.

        Args:
            message: Log message to write
        """
        # Check if rotation needed before writing
        if self.should_rotate():
            self.rotate()

        # Write message
        with open(self.filename, "a", encoding="utf-8") as f:
            f.write(message + "\n")


def setup_logging(config: LoggingConfig) -> None:
    """Configure structured logging based on configuration.

    Sets up structlog with appropriate processors for JSON or console
    output, configures log levels, and sets up file rotation if configured.

    Args:
        config: Logging configuration

    Example:
        >>> from src.utils.config import get_config
        >>> setup_logging(get_config().logging)
    """
    # Convert log level string to logging constant
    log_level = getattr(logging, config.level.upper())

    # Define processor chain
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,  # Merge bound context
        add_timestamp,  # Add ISO timestamp
        add_log_level,  # Add log level
        structlog.processors.StackInfoRenderer(),  # Render stack info
        format_exception,  # Format exceptions
        censor_sensitive_data,  # Remove sensitive data
    ]

    # Choose renderer based on format
    if config.format == "json":
        # JSON format for production
        processors = shared_processors + [
            structlog.processors.JSONRenderer()
        ]
    else:
        # Console format for development
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True)
        ]

    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure stdlib logging to integrate with structlog
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    # Setup file handler if file path specified
    if config.file:
        file_handler = RotatingFileHandler(
            filename=config.file,
            max_bytes=config.max_size_mb * 1024 * 1024,  # Convert MB to bytes
            backup_count=5,
        )

        # Add custom handler to root logger
        root_logger = logging.getLogger()

        # Create a handler that writes to rotating file
        class StructlogFileHandler(logging.Handler):
            def emit(self, record):
                try:
                    msg = self.format(record)
                    file_handler.write(msg)
                except Exception:
                    self.handleError(record)

        file_log_handler = StructlogFileHandler()
        file_log_handler.setLevel(log_level)
        root_logger.addHandler(file_log_handler)


def get_logger(component: Optional[str] = None) -> structlog.BoundLogger:
    """Get a logger instance with optional component binding.

    Args:
        component: Component name to bind to logger (e.g., 'cli_pool', 'conversation_manager')

    Returns:
        Bound logger instance

    Example:
        >>> log = get_logger("conversation_manager")
        >>> log.info("request_received", request_id="abc123")
    """
    logger = structlog.get_logger()

    if component:
        logger = logger.bind(component=component)

    return logger


def bind_context(**kwargs: Any) -> None:
    """Bind context variables to current logger.

    Context variables are automatically included in all subsequent log
    messages until cleared. Thread-safe using contextvars.

    Args:
        **kwargs: Context variables to bind (e.g., request_id, session_id, trace_id)

    Example:
        >>> bind_context(request_id="req-123", session_id="sess-456")
        >>> log = get_logger()
        >>> log.info("processing")  # Automatically includes request_id and session_id
    """
    structlog.contextvars.bind_contextvars(**kwargs)


def clear_context() -> None:
    """Clear all bound context variables.

    Example:
        >>> bind_context(request_id="req-123")
        >>> log.info("processing")  # Includes request_id
        >>> clear_context()
        >>> log.info("done")  # No request_id
    """
    structlog.contextvars.clear_contextvars()


def unbind_context(*keys: str) -> None:
    """Remove specific context variables.

    Args:
        *keys: Keys to remove from context

    Example:
        >>> bind_context(request_id="req-123", session_id="sess-456")
        >>> unbind_context("request_id")  # Removes only request_id
        >>> log.info("processing")  # Includes session_id but not request_id
    """
    structlog.contextvars.unbind_contextvars(*keys)
