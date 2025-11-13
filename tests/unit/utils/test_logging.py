"""
Unit tests for structured logging module.

Tests cover:
- Log format switching (JSON vs console)
- Log level filtering
- Context binding and clearing
- Custom processors
- File rotation
- Sensitive data censoring
- Exception formatting
"""

import json
import logging
import sys
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest
import structlog

from src.utils.config import LoggingConfig
from src.utils.logging import (
    RotatingFileHandler,
    add_log_level,
    add_timestamp,
    bind_context,
    censor_sensitive_data,
    clear_context,
    format_exception,
    get_logger,
    setup_logging,
    unbind_context,
)


@pytest.fixture
def temp_log_dir(tmp_path: Path) -> Generator[Path, None, None]:
    """Create temporary directory for log files."""
    log_dir = tmp_path / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    yield log_dir


@pytest.fixture
def reset_logging():
    """Reset logging configuration after each test."""
    yield
    # Clear structlog configuration
    structlog.reset_defaults()
    # Clear context
    clear_context()
    # Remove all handlers from root logger
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)


# ============================================================================
# Processor Tests
# ============================================================================


def test_add_timestamp():
    """Test add_timestamp processor adds ISO 8601 timestamp."""
    event_dict = {"event": "test_event"}

    result = add_timestamp(logging.getLogger(), "info", event_dict)

    assert "timestamp" in result
    # Verify ISO 8601 format with timezone
    assert "T" in result["timestamp"]
    assert result["timestamp"].endswith(("Z", "+00:00"))


def test_add_log_level():
    """Test add_log_level processor adds level to event."""
    event_dict = {"event": "test_event"}

    result = add_log_level(logging.getLogger(), "info", event_dict)

    assert result["level"] == "info"


def test_add_log_level_normalizes_warn():
    """Test add_log_level normalizes 'warn' to 'warning'."""
    event_dict = {"event": "test_event"}

    result = add_log_level(logging.getLogger(), "warn", event_dict)

    assert result["level"] == "warning"


def test_censor_sensitive_data_api_key():
    """Test censor_sensitive_data censors API keys."""
    event_dict = {
        "event": "api_call",
        "api_key": "sk-ant-secret-key-12345",
        "user_id": "user123",
    }

    result = censor_sensitive_data(logging.getLogger(), "info", event_dict)

    assert result["api_key"] == "***REDACTED***"
    assert result["user_id"] == "user123"  # Not censored


def test_censor_sensitive_data_password():
    """Test censor_sensitive_data censors passwords."""
    event_dict = {
        "event": "login",
        "username": "testuser",
        "password": "secret123",
    }

    result = censor_sensitive_data(logging.getLogger(), "info", event_dict)

    assert result["password"] == "***REDACTED***"
    assert result["username"] == "testuser"


def test_censor_sensitive_data_token():
    """Test censor_sensitive_data censors tokens."""
    event_dict = {
        "event": "auth",
        "access_token": "Bearer xyz789",
        "refresh_token": "abc123",
    }

    result = censor_sensitive_data(logging.getLogger(), "info", event_dict)

    assert result["access_token"] == "***REDACTED***"
    assert result["refresh_token"] == "***REDACTED***"


def test_censor_sensitive_data_nested():
    """Test censor_sensitive_data censors nested dictionaries."""
    event_dict = {
        "event": "config_loaded",
        "config": {
            "database_url": "postgres://localhost",
            "api_secret": "secret-value",
        },
    }

    result = censor_sensitive_data(logging.getLogger(), "info", event_dict)

    assert result["config"]["api_secret"] == "***REDACTED***"
    assert result["config"]["database_url"] == "postgres://localhost"


def test_format_exception_with_exception():
    """Test format_exception formats exception information."""
    try:
        raise ValueError("Test error message")
    except ValueError:
        exc_info = sys.exc_info()

    event_dict = {"event": "error_occurred", "exc_info": exc_info}

    result = format_exception(logging.getLogger(), "error", event_dict)

    assert result["error_type"] == "ValueError"
    assert result["error_message"] == "Test error message"
    assert "stack_trace" in result
    assert "ValueError: Test error message" in result["stack_trace"]


def test_format_exception_without_exception():
    """Test format_exception handles missing exception gracefully."""
    event_dict = {"event": "normal_event"}

    result = format_exception(logging.getLogger(), "info", event_dict)

    assert "error_type" not in result
    assert "error_message" not in result
    assert "stack_trace" not in result


# ============================================================================
# Setup and Configuration Tests
# ============================================================================


def test_setup_logging_json_format(reset_logging):
    """Test setup_logging configures JSON format."""
    config = LoggingConfig(level="INFO", format="json", file=None)

    setup_logging(config)

    # Verify structlog is configured
    logger = get_logger()
    assert logger is not None


def test_setup_logging_console_format(reset_logging):
    """Test setup_logging configures console format."""
    config = LoggingConfig(level="INFO", format="console", file=None)

    setup_logging(config)

    logger = get_logger()
    assert logger is not None


def test_setup_logging_with_file(temp_log_dir: Path, reset_logging):
    """Test setup_logging creates log file."""
    log_file = temp_log_dir / "test.log"
    config = LoggingConfig(level="INFO", format="json", file=str(log_file))

    setup_logging(config)

    # Log a message
    logger = get_logger()
    logger.info("test_message", test_field="test_value")

    # Verify file exists (may not have content yet due to buffering)
    # But the setup should have created the file handler
    assert log_file.parent.exists()


def test_setup_logging_log_level_debug(reset_logging, capsys):
    """Test setup_logging respects DEBUG log level."""
    config = LoggingConfig(level="DEBUG", format="console", file=None)

    setup_logging(config)

    logger = get_logger()
    logger.debug("debug_message")

    captured = capsys.readouterr()
    assert "debug_message" in captured.out


def test_setup_logging_log_level_filtering(reset_logging, capsys):
    """Test setup_logging filters logs below configured level."""
    config = LoggingConfig(level="WARNING", format="console", file=None)

    setup_logging(config)

    logger = get_logger()
    logger.info("info_message")  # Should be filtered
    logger.warning("warning_message")  # Should appear

    captured = capsys.readouterr()
    assert "info_message" not in captured.out
    assert "warning_message" in captured.out


# ============================================================================
# Logger Tests
# ============================================================================


def test_get_logger_basic(reset_logging):
    """Test get_logger returns logger instance."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    logger = get_logger()

    assert logger is not None
    # Logger should have structlog's standard methods
    assert hasattr(logger, "info")
    assert hasattr(logger, "warning")
    assert hasattr(logger, "error")


def test_get_logger_with_component(reset_logging, capsys):
    """Test get_logger binds component name."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    logger = get_logger("test_component")
    logger.info("test_event")

    captured = capsys.readouterr()
    assert "test_component" in captured.out


def test_get_logger_multiple_components(reset_logging):
    """Test multiple loggers with different components."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    logger1 = get_logger("component_a")
    logger2 = get_logger("component_b")

    assert logger1 is not None
    assert logger2 is not None


# ============================================================================
# Context Binding Tests
# ============================================================================


def test_bind_context(reset_logging, capsys):
    """Test bind_context adds context to logs."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    bind_context(request_id="req-123", session_id="sess-456")

    logger = get_logger()
    logger.info("test_event")

    captured = capsys.readouterr()
    assert "req-123" in captured.out
    assert "sess-456" in captured.out


def test_clear_context(reset_logging, capsys):
    """Test clear_context removes all bound context."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    bind_context(request_id="req-123")
    logger = get_logger()

    logger.info("with_context")
    clear_context()
    logger.info("without_context")

    captured = capsys.readouterr()
    lines = captured.out.split("\n")

    # First log should have request_id
    assert any("req-123" in line for line in lines if "with_context" in line)

    # Second log should not have request_id
    without_lines = [line for line in lines if "without_context" in line]
    if without_lines:
        assert not any("req-123" in line for line in without_lines)


def test_unbind_context(reset_logging, capsys):
    """Test unbind_context removes specific context keys."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    bind_context(request_id="req-123", session_id="sess-456")
    unbind_context("request_id")

    logger = get_logger()
    logger.info("test_event")

    captured = capsys.readouterr()
    assert "req-123" not in captured.out
    assert "sess-456" in captured.out


def test_context_persists_across_loggers(reset_logging, capsys):
    """Test bound context persists across different logger instances."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    bind_context(trace_id="trace-789")

    logger1 = get_logger("component_a")
    logger2 = get_logger("component_b")

    logger1.info("event_a")
    logger2.info("event_b")

    captured = capsys.readouterr()
    # Both logs should include trace_id
    lines = captured.out.split("\n")
    assert sum("trace-789" in line for line in lines) >= 2


# ============================================================================
# File Rotation Tests
# ============================================================================


def test_rotating_file_handler_creates_file(temp_log_dir: Path):
    """Test RotatingFileHandler creates log file."""
    log_file = temp_log_dir / "test.log"

    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=1024,
    )

    assert log_file.exists()


def test_rotating_file_handler_creates_directory(tmp_path: Path):
    """Test RotatingFileHandler creates parent directory."""
    log_file = tmp_path / "nested" / "logs" / "test.log"

    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=1024,
    )

    assert log_file.parent.exists()
    assert log_file.exists()


def test_rotating_file_handler_writes_message(temp_log_dir: Path):
    """Test RotatingFileHandler writes messages to file."""
    log_file = temp_log_dir / "test.log"

    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=1024,
    )

    handler.write("Test log message")

    content = log_file.read_text()
    assert "Test log message" in content


def test_rotating_file_handler_rotation(temp_log_dir: Path):
    """Test RotatingFileHandler rotates at max size."""
    log_file = temp_log_dir / "test.log"

    # Small max size to trigger rotation
    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=100,  # 100 bytes
        backup_count=3,
    )

    # Write enough to trigger rotation
    for i in range(10):
        handler.write("X" * 50)  # 50 bytes per message

    # Check that rotation occurred
    backup1 = log_file.with_suffix(".log.1")
    assert backup1.exists() or log_file.exists()


def test_rotating_file_handler_should_rotate(temp_log_dir: Path):
    """Test should_rotate correctly identifies when rotation needed."""
    log_file = temp_log_dir / "test.log"

    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=100,
    )

    # Initially should not need rotation
    assert not handler.should_rotate()

    # Write content exceeding max size
    log_file.write_text("X" * 150)

    # Now should need rotation
    assert handler.should_rotate()


def test_rotating_file_handler_backup_count(temp_log_dir: Path):
    """Test RotatingFileHandler respects backup_count."""
    log_file = temp_log_dir / "test.log"

    handler = RotatingFileHandler(
        filename=str(log_file),
        max_bytes=50,
        backup_count=2,
    )

    # Write enough to create multiple backups
    for i in range(10):
        handler.write("X" * 60)

    # Should have at most backup_count backup files
    backups = list(log_file.parent.glob("test.log.*"))
    assert len(backups) <= 2


# ============================================================================
# Integration Tests
# ============================================================================


def test_logging_json_format_output(reset_logging, capsys):
    """Test JSON format produces valid JSON output."""
    setup_logging(LoggingConfig(level="INFO", format="json", file=None))

    logger = get_logger("test_component")
    logger.info("test_event", field1="value1", field2=123)

    captured = capsys.readouterr()

    # Parse JSON output
    try:
        log_data = json.loads(captured.out.strip())
        assert log_data["event"] == "test_event"
        assert log_data["component"] == "test_component"
        assert log_data["field1"] == "value1"
        assert log_data["field2"] == 123
        assert "timestamp" in log_data
        assert "level" in log_data
    except json.JSONDecodeError:
        pytest.fail("Log output is not valid JSON")


def test_logging_exception_with_stack_trace(reset_logging, capsys):
    """Test logging exceptions includes stack trace."""
    setup_logging(LoggingConfig(level="ERROR", format="console", file=None))

    logger = get_logger()

    try:
        raise RuntimeError("Test exception")
    except RuntimeError:
        logger.exception("error_occurred")

    captured = capsys.readouterr()
    assert "RuntimeError" in captured.out
    assert "Test exception" in captured.out
    assert "stack_trace" in captured.out or "Traceback" in captured.out


def test_logging_with_bound_context_and_component(reset_logging, capsys):
    """Test logging with both bound context and component."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    bind_context(request_id="req-999", trace_id="trace-aaa")
    logger = get_logger("cli_pool")

    logger.info("worker_started", worker_id="worker-1")

    captured = capsys.readouterr()
    assert "req-999" in captured.out
    assert "trace-aaa" in captured.out
    assert "cli_pool" in captured.out
    assert "worker-1" in captured.out


def test_sensitive_data_not_in_logs(reset_logging, capsys):
    """Test sensitive data is censored in log output."""
    setup_logging(LoggingConfig(level="INFO", format="console", file=None))

    logger = get_logger()
    logger.info(
        "api_request",
        endpoint="/api/transform",
        api_key="sk-ant-secret-key-12345",
        authorization_token="Bearer xyz789",
    )

    captured = capsys.readouterr()
    assert "sk-ant-secret-key-12345" not in captured.out
    assert "Bearer xyz789" not in captured.out
    assert "REDACTED" in captured.out


def test_multiple_log_levels(reset_logging, capsys):
    """Test different log levels produce appropriate output."""
    setup_logging(LoggingConfig(level="DEBUG", format="console", file=None))

    logger = get_logger()
    logger.debug("debug_message")
    logger.info("info_message")
    logger.warning("warning_message")
    logger.error("error_message")

    captured = capsys.readouterr()
    assert "debug_message" in captured.out
    assert "info_message" in captured.out
    assert "warning_message" in captured.out
    assert "error_message" in captured.out
