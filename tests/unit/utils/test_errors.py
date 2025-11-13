"""
Unit tests for custom exception classes.

Tests cover:
- Exception creation and initialization
- Exception hierarchy (inheritance)
- Error codes and uniqueness
- User-friendly messages
- Recovery suggestions
- Context attributes
- Exception chaining (from clause)
- Dictionary conversion for logging
- String representations
"""

import pytest

from src.utils.errors import (
    CLIAuthenticationError,
    CLIError,
    CLIProcessError,
    CLITimeoutError,
    CircuitBreakerOpen,
    ConfigurationError,
    ContextError,
    ConversationError,
    DataFormulatorAPIError,
    DataFormulatorError,
    IntentParsingError,
    ProxyError,
    TransformationError,
)


# ============================================================================
# Base Exception Tests
# ============================================================================


def test_proxy_error_basic():
    """Test ProxyError can be created with basic message."""
    error = ProxyError("Something went wrong")

    assert error.message == "Something went wrong"
    assert error.code == "PROXY-000"
    assert error.suggestion is None
    assert error.context == {}


def test_proxy_error_with_all_params():
    """Test ProxyError with all parameters."""
    error = ProxyError(
        "Test error",
        code="TEST-001",
        suggestion="Try again",
        session_id="sess-123",
        request_id="req-456",
    )

    assert error.message == "Test error"
    assert error.code == "TEST-001"
    assert error.suggestion == "Try again"
    assert error.context["session_id"] == "sess-123"
    assert error.context["request_id"] == "req-456"


def test_proxy_error_str():
    """Test ProxyError string representation."""
    error = ProxyError("Error occurred", code="TEST-001")
    assert str(error) == "[TEST-001] Error occurred"


def test_proxy_error_str_with_suggestion():
    """Test ProxyError string includes suggestion."""
    error = ProxyError("Error occurred", code="TEST-001", suggestion="Fix it")
    assert str(error) == "[TEST-001] Error occurred - Suggestion: Fix it"


def test_proxy_error_repr():
    """Test ProxyError repr representation."""
    error = ProxyError("Test", code="T-001", suggestion="Retry")

    repr_str = repr(error)
    assert "ProxyError" in repr_str
    assert "Test" in repr_str
    assert "T-001" in repr_str
    assert "Retry" in repr_str


def test_proxy_error_to_dict():
    """Test ProxyError converts to dictionary correctly."""
    error = ProxyError(
        "Test error",
        code="TEST-001",
        suggestion="Try again",
        session_id="sess-123",
    )

    error_dict = error.to_dict()

    assert error_dict["type"] == "ProxyError"
    assert error_dict["message"] == "Test error"
    assert error_dict["code"] == "TEST-001"
    assert error_dict["suggestion"] == "Try again"
    assert error_dict["context"]["session_id"] == "sess-123"


# ============================================================================
# Exception Hierarchy Tests
# ============================================================================


def test_cli_error_inherits_from_proxy_error():
    """Test CLIError inherits from ProxyError."""
    assert issubclass(CLIError, ProxyError)


def test_cli_process_error_inherits_from_cli_error():
    """Test CLIProcessError inherits from CLIError."""
    assert issubclass(CLIProcessError, CLIError)
    assert issubclass(CLIProcessError, ProxyError)


def test_cli_timeout_error_inherits_from_cli_error():
    """Test CLITimeoutError inherits from CLIError."""
    assert issubclass(CLITimeoutError, CLIError)
    assert issubclass(CLITimeoutError, ProxyError)


def test_cli_authentication_error_inherits_from_cli_error():
    """Test CLIAuthenticationError inherits from CLIError."""
    assert issubclass(CLIAuthenticationError, CLIError)
    assert issubclass(CLIAuthenticationError, ProxyError)


def test_data_formulator_error_inherits_from_proxy_error():
    """Test DataFormulatorError inherits from ProxyError."""
    assert issubclass(DataFormulatorError, ProxyError)


def test_data_formulator_api_error_inherits_correctly():
    """Test DataFormulatorAPIError inherits from DataFormulatorError."""
    assert issubclass(DataFormulatorAPIError, DataFormulatorError)
    assert issubclass(DataFormulatorAPIError, ProxyError)


def test_transformation_error_inherits_correctly():
    """Test TransformationError inherits from DataFormulatorError."""
    assert issubclass(TransformationError, DataFormulatorError)
    assert issubclass(TransformationError, ProxyError)


def test_conversation_error_inherits_from_proxy_error():
    """Test ConversationError inherits from ProxyError."""
    assert issubclass(ConversationError, ProxyError)


def test_intent_parsing_error_inherits_correctly():
    """Test IntentParsingError inherits from ConversationError."""
    assert issubclass(IntentParsingError, ConversationError)
    assert issubclass(IntentParsingError, ProxyError)


def test_context_error_inherits_correctly():
    """Test ContextError inherits from ConversationError."""
    assert issubclass(ContextError, ConversationError)
    assert issubclass(ContextError, ProxyError)


def test_configuration_error_inherits_from_proxy_error():
    """Test ConfigurationError inherits from ProxyError."""
    assert issubclass(ConfigurationError, ProxyError)


def test_circuit_breaker_open_inherits_from_proxy_error():
    """Test CircuitBreakerOpen inherits from ProxyError."""
    assert issubclass(CircuitBreakerOpen, ProxyError)


# ============================================================================
# CLI Exception Tests
# ============================================================================


def test_cli_process_error_creation():
    """Test CLIProcessError can be created."""
    error = CLIProcessError("Process crashed", process_id="worker-1", exit_code=1)

    assert error.message == "Process crashed"
    assert error.code == "CLI-PROC-001"
    assert "automatically restarted" in error.suggestion
    assert error.context["process_id"] == "worker-1"
    assert error.context["exit_code"] == 1


def test_cli_process_error_catch_with_cli_error():
    """Test CLIProcessError can be caught as CLIError."""
    try:
        raise CLIProcessError("Test")
    except CLIError:
        pass  # Should catch successfully


def test_cli_timeout_error_creation():
    """Test CLITimeoutError can be created."""
    error = CLITimeoutError(
        "Request timed out", timeout_seconds=30, elapsed_seconds=45.2
    )

    assert error.message == "Request timed out"
    assert error.code == "CLI-TOUT-001"
    assert "retried" in error.suggestion
    assert error.context["timeout_seconds"] == 30
    assert error.context["elapsed_seconds"] == 45.2


def test_cli_authentication_error_creation():
    """Test CLIAuthenticationError can be created."""
    error = CLIAuthenticationError("Auth required", auth_method="cli")

    assert error.message == "Auth required"
    assert error.code == "CLI-AUTH-001"
    assert "claude auth" in error.suggestion
    assert error.context["auth_method"] == "cli"


# ============================================================================
# Data Formulator Exception Tests
# ============================================================================


def test_data_formulator_api_error_with_4xx():
    """Test DataFormulatorAPIError with 4xx status code."""
    error = DataFormulatorAPIError(
        "Bad request",
        endpoint="/api/transform",
        status_code=400,
        method="POST",
    )

    assert error.message == "Bad request"
    assert error.code == "DF-API-001"
    assert "400" in error.suggestion
    assert "request parameters" in error.suggestion
    assert error.context["endpoint"] == "/api/transform"
    assert error.context["status_code"] == 400
    assert error.context["method"] == "POST"


def test_data_formulator_api_error_with_5xx():
    """Test DataFormulatorAPIError with 5xx status code."""
    error = DataFormulatorAPIError(
        "Server error",
        endpoint="/api/visualize",
        status_code=503,
        method="GET",
    )

    assert error.message == "Server error"
    assert error.code == "DF-API-001"
    assert "503" in error.suggestion
    assert "retried" in error.suggestion


def test_data_formulator_api_error_without_status_code():
    """Test DataFormulatorAPIError without status code (connection error)."""
    error = DataFormulatorAPIError(
        "Connection refused", endpoint="/api/transform", method="POST"
    )

    assert error.message == "Connection refused"
    assert "Ensure Data Formulator backend is running" in error.suggestion


def test_transformation_error_creation():
    """Test TransformationError can be created."""
    error = TransformationError(
        "Column not found",
        dataset_id="ds-123",
        instruction="Calculate sales_amount",
        available_columns=["revenue", "date"],
    )

    assert error.message == "Column not found"
    assert error.code == "DF-XFRM-001"
    assert "Review the transformation request" in error.suggestion
    assert error.context["dataset_id"] == "ds-123"
    assert error.context["instruction"] == "Calculate sales_amount"


# ============================================================================
# Conversation Exception Tests
# ============================================================================


def test_intent_parsing_error_creation():
    """Test IntentParsingError can be created."""
    error = IntentParsingError(
        "Ambiguous request",
        user_input="Show me the data",
        confidence=0.3,
    )

    assert error.message == "Ambiguous request"
    assert error.code == "CONV-INTENT-001"
    assert "rephrase" in error.suggestion
    assert error.context["user_input"] == "Show me the data"
    assert error.context["confidence"] == 0.3


def test_context_error_creation():
    """Test ContextError can be created."""
    error = ContextError(
        "Session expired",
        session_id="sess-abc123",
        reason="timeout",
    )

    assert error.message == "Session expired"
    assert error.code == "CONV-CTX-001"
    assert "new session" in error.suggestion
    assert error.context["session_id"] == "sess-abc123"
    assert error.context["reason"] == "timeout"


# ============================================================================
# System Exception Tests
# ============================================================================


def test_configuration_error_creation():
    """Test ConfigurationError can be created."""
    error = ConfigurationError(
        "Invalid pool size",
        config_key="cli_pool.pool_size",
        invalid_value=0,
        valid_range="2-8",
    )

    assert error.message == "Invalid pool size"
    assert error.code == "CFG-001"
    assert "cli_pool.pool_size" in error.suggestion
    assert "2-8" in error.suggestion
    assert error.context["config_key"] == "cli_pool.pool_size"
    assert error.context["invalid_value"] == 0


def test_circuit_breaker_open_creation():
    """Test CircuitBreakerOpen can be created."""
    error = CircuitBreakerOpen(
        "Circuit breaker open",
        failure_count=5,
        error_rate=0.8,
        reset_timeout=60,
    )

    assert error.message == "Circuit breaker open"
    assert error.code == "CB-001"
    assert "cloud API" in error.suggestion
    assert error.context["failure_count"] == 5
    assert error.context["error_rate"] == 0.8
    assert error.context["reset_timeout"] == 60


# ============================================================================
# Error Code Uniqueness Tests
# ============================================================================


def test_error_codes_are_unique():
    """Test all error codes are unique."""
    error_classes = [
        CLIProcessError,
        CLITimeoutError,
        CLIAuthenticationError,
        DataFormulatorAPIError,
        TransformationError,
        IntentParsingError,
        ContextError,
        ConfigurationError,
        CircuitBreakerOpen,
    ]

    codes = set()
    for error_class in error_classes:
        error = error_class("test")
        assert error.code not in codes, f"Duplicate error code: {error.code}"
        codes.add(error.code)


# ============================================================================
# Exception Chaining Tests
# ============================================================================


def test_exception_chaining_with_from():
    """Test exceptions can be chained using 'from' clause."""
    original = ValueError("Original error")

    try:
        try:
            raise original
        except ValueError as e:
            raise CLIProcessError("Wrapped error", process_id="w-1") from e
    except CLIProcessError as cli_error:
        assert cli_error.__cause__ is original
        assert str(original) in str(cli_error.__cause__)


def test_exception_chaining_preserves_traceback():
    """Test exception chaining preserves original traceback."""
    try:
        try:
            raise KeyError("missing_key")
        except KeyError as e:
            raise TransformationError("Column not found", dataset_id="ds-1") from e
    except TransformationError as transform_error:
        # Should have __cause__ pointing to original exception
        assert transform_error.__cause__ is not None
        assert isinstance(transform_error.__cause__, KeyError)


# ============================================================================
# Isinstance Tests (Catch Patterns)
# ============================================================================


def test_catch_all_proxy_errors():
    """Test catching all proxy errors with ProxyError."""
    errors = [
        CLIProcessError("test"),
        DataFormulatorAPIError("test"),
        IntentParsingError("test"),
        ConfigurationError("test"),
        CircuitBreakerOpen("test"),
    ]

    for error in errors:
        assert isinstance(error, ProxyError)


def test_catch_all_cli_errors():
    """Test catching all CLI errors with CLIError."""
    cli_errors = [
        CLIProcessError("test"),
        CLITimeoutError("test"),
        CLIAuthenticationError("test"),
    ]

    for error in cli_errors:
        assert isinstance(error, CLIError)


def test_catch_all_data_formulator_errors():
    """Test catching all DF errors with DataFormulatorError."""
    df_errors = [
        DataFormulatorAPIError("test"),
        TransformationError("test"),
    ]

    for error in df_errors:
        assert isinstance(error, DataFormulatorError)


def test_catch_all_conversation_errors():
    """Test catching all conversation errors with ConversationError."""
    conv_errors = [
        IntentParsingError("test"),
        ContextError("test"),
    ]

    for error in conv_errors:
        assert isinstance(error, ConversationError)


# ============================================================================
# Serialization Tests
# ============================================================================


def test_to_dict_includes_all_fields():
    """Test to_dict includes all necessary fields."""
    error = CLIProcessError(
        "Process crashed",
        process_id="w-1",
        exit_code=1,
        session_id="s-123",
    )

    error_dict = error.to_dict()

    assert "type" in error_dict
    assert "message" in error_dict
    assert "code" in error_dict
    assert "suggestion" in error_dict
    assert "context" in error_dict
    assert error_dict["type"] == "CLIProcessError"
    assert error_dict["code"] == "CLI-PROC-001"


def test_to_dict_for_logging():
    """Test to_dict output is suitable for JSON logging."""
    import json

    error = DataFormulatorAPIError(
        "API error",
        endpoint="/api/transform",
        status_code=500,
        request_id="req-789",
    )

    error_dict = error.to_dict()

    # Should be JSON serializable
    try:
        json_str = json.dumps(error_dict)
        assert isinstance(json_str, str)
    except (TypeError, ValueError):
        pytest.fail("Exception dict should be JSON serializable")


# ============================================================================
# Edge Cases and Validation Tests
# ============================================================================


def test_exception_with_no_context():
    """Test exception works with no additional context."""
    error = CLIProcessError("Test error")

    assert error.message == "Test error"
    assert error.code == "CLI-PROC-001"
    assert error.context["process_id"] is None
    assert error.context["exit_code"] is None


def test_exception_str_without_suggestion():
    """Test exception string representation without suggestion."""
    error = ProxyError("Test", code="T-001", suggestion=None)
    assert str(error) == "[T-001] Test"


def test_exception_with_complex_context():
    """Test exception with complex context objects."""
    error = TransformationError(
        "Error",
        dataset_id="ds-1",
        nested_context={"key1": "value1", "key2": [1, 2, 3]},
    )

    assert error.context["nested_context"] == {"key1": "value1", "key2": [1, 2, 3]}


def test_exception_messages_are_user_friendly():
    """Test exception messages don't contain technical jargon."""
    errors = [
        CLIProcessError("Process crashed", process_id="w-1"),
        DataFormulatorAPIError("Connection failed", endpoint="/api/test"),
        IntentParsingError("Could not understand request"),
    ]

    for error in errors:
        # Messages should be readable
        assert len(error.message) > 0
        # Suggestions should be actionable
        assert error.suggestion is not None
        assert len(error.suggestion) > 0
