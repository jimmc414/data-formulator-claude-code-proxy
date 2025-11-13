"""
Custom exception classes for the Claude Code Data Formulator Proxy.

This module defines a comprehensive exception hierarchy for error handling
across all components of the proxy system. Each exception includes:
- User-friendly error messages
- Unique error codes for tracking
- Recovery suggestions
- Context attributes for debugging

Exception Hierarchy:
    ProxyError (base)
    ├── CLIError
    │   ├── CLIProcessError
    │   ├── CLITimeoutError
    │   └── CLIAuthenticationError
    ├── DataFormulatorError
    │   ├── DataFormulatorAPIError
    │   └── TransformationError
    ├── ConversationError
    │   ├── IntentParsingError
    │   └── ContextError
    ├── ConfigurationError
    └── CircuitBreakerOpen

Usage:
    from src.utils.errors import CLIProcessError

    try:
        process.start()
    except Exception as e:
        raise CLIProcessError(
            "Failed to start CLI process",
            process_id=proc.id,
            exit_code=proc.returncode
        ) from e
"""

from typing import Any, Dict, Optional


class ProxyError(Exception):
    """Base exception for all proxy errors.

    All custom exceptions in this system inherit from ProxyError,
    allowing catch-all error handling when needed.

    Attributes:
        message: Human-readable error message (no sensitive data)
        code: Unique error code (e.g., "CLI-PROC-001")
        suggestion: Recovery suggestion for user
        context: Additional context dictionary

    Example:
        >>> raise ProxyError("Something went wrong", code="PROXY-000")
    """

    def __init__(
        self,
        message: str,
        code: str = "PROXY-000",
        suggestion: Optional[str] = None,
        **context: Any,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.suggestion = suggestion
        self.context = context

    def __str__(self) -> str:
        """Return formatted error string.

        Returns:
            Formatted string: [CODE] Message - Suggestion: ...
        """
        parts = [f"[{self.code}] {self.message}"]
        if self.suggestion:
            parts.append(f"Suggestion: {self.suggestion}")
        return " - ".join(parts)

    def __repr__(self) -> str:
        """Return detailed representation for debugging."""
        return (
            f"{self.__class__.__name__}("
            f"message={self.message!r}, "
            f"code={self.code!r}, "
            f"suggestion={self.suggestion!r}, "
            f"context={self.context!r})"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for structured logging.

        Returns:
            Dictionary with exception details suitable for JSON logging
        """
        return {
            "type": self.__class__.__name__,
            "message": self.message,
            "code": self.code,
            "suggestion": self.suggestion,
            "context": self.context,
        }


# ============================================================================
# CLI-Related Exceptions
# ============================================================================


class CLIError(ProxyError):
    """Base exception for Claude Code CLI errors.

    Raised when any error occurs related to Claude Code CLI operations.
    Specific CLI error types inherit from this class.
    """

    pass


class CLIProcessError(CLIError):
    """CLI process spawn, communication, or execution error.

    Raised when:
    - Subprocess fails to spawn
    - Process crashes during execution
    - Communication pipe breaks
    - Process returns non-zero exit code
    - Health check fails

    Recovery:
    - Automatic worker restart triggered
    - Request routed to different worker
    - Fallback to Anthropic API if all workers fail

    Attributes:
        process_id: Identifier of the failed process
        exit_code: Process exit code (if available)

    Example:
        >>> try:
        ...     process.start()
        ... except Exception as e:
        ...     raise CLIProcessError(
        ...         "Process crashed during execution",
        ...         process_id="worker-2",
        ...         exit_code=1
        ...     ) from e
    """

    def __init__(
        self,
        message: str,
        process_id: Optional[str] = None,
        exit_code: Optional[int] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="CLI-PROC-001",
            suggestion="The CLI worker will be automatically restarted. If this persists, check CLI installation and authentication.",
            process_id=process_id,
            exit_code=exit_code,
            **context,
        )


class CLITimeoutError(CLIError):
    """CLI request exceeded timeout limit.

    Raised when:
    - Request takes longer than configured timeout (default: 30s)
    - Health check times out (>5s)
    - Process initialization times out (>10s)

    Recovery:
    - Automatic retry with exponential backoff
    - If retries exhausted, route to different worker
    - Consider increasing timeout for complex requests

    Attributes:
        timeout_seconds: Configured timeout value
        elapsed_seconds: Actual elapsed time

    Example:
        >>> raise CLITimeoutError(
        ...     "Request exceeded 30s timeout",
        ...     timeout_seconds=30,
        ...     elapsed_seconds=45.2
        ... )
    """

    def __init__(
        self,
        message: str,
        timeout_seconds: Optional[float] = None,
        elapsed_seconds: Optional[float] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="CLI-TOUT-001",
            suggestion="The request will be retried. For complex operations, consider simplifying the request or increasing the timeout in configuration.",
            timeout_seconds=timeout_seconds,
            elapsed_seconds=elapsed_seconds,
            **context,
        )


class CLIAuthenticationError(CLIError):
    """Claude Code CLI authentication failed.

    Raised when:
    - API key is missing or invalid
    - Authentication has expired
    - `claude auth` has not been run
    - Permissions are insufficient

    Recovery:
    - User must run `claude auth` command
    - Or set ANTHROPIC_API_KEY environment variable
    - Or provide valid API key in configuration

    Example:
        >>> raise CLIAuthenticationError(
        ...     "Claude CLI authentication required",
        ...     auth_method="cli"
        ... )
    """

    def __init__(
        self, message: str, auth_method: Optional[str] = None, **context: Any
    ) -> None:
        super().__init__(
            message=message,
            code="CLI-AUTH-001",
            suggestion="Run 'claude auth' to authenticate, or set ANTHROPIC_API_KEY environment variable with your API key.",
            auth_method=auth_method,
            **context,
        )


# ============================================================================
# Data Formulator Exceptions
# ============================================================================


class DataFormulatorError(ProxyError):
    """Base exception for Data Formulator backend errors.

    Raised when any error occurs related to Data Formulator operations.
    Specific DF error types inherit from this class.
    """

    pass


class DataFormulatorAPIError(DataFormulatorError):
    """HTTP error calling Data Formulator API.

    Raised when:
    - Connection to Data Formulator backend fails
    - HTTP 4xx errors (client errors)
    - HTTP 5xx errors (server errors)
    - Network timeouts
    - SSL/TLS errors

    Recovery:
    - Automatic retry with exponential backoff for 5xx errors
    - Circuit breaker opens after 5 consecutive failures
    - User must fix the issue for 4xx errors

    Attributes:
        endpoint: API endpoint that was called
        status_code: HTTP status code (if available)
        method: HTTP method (GET, POST, etc.)

    Example:
        >>> raise DataFormulatorAPIError(
        ...     "Data Formulator backend not responding",
        ...     endpoint="/api/transform",
        ...     status_code=503,
        ...     method="POST"
        ... )
    """

    def __init__(
        self,
        message: str,
        endpoint: Optional[str] = None,
        status_code: Optional[int] = None,
        method: Optional[str] = None,
        **context: Any,
    ) -> None:
        # Provide different suggestions based on status code
        if status_code and 400 <= status_code < 500:
            suggestion = f"HTTP {status_code} error. Check your request parameters and data format."
        elif status_code and 500 <= status_code < 600:
            suggestion = f"HTTP {status_code} server error. The request will be retried. If this persists, check Data Formulator server logs."
        else:
            suggestion = "Ensure Data Formulator backend is running on the configured port. Check connectivity and firewall settings."

        super().__init__(
            message=message,
            code="DF-API-001",
            suggestion=suggestion,
            endpoint=endpoint,
            status_code=status_code,
            method=method,
            **context,
        )


class TransformationError(DataFormulatorError):
    """Data transformation execution failed.

    Raised when:
    - Generated pandas code has syntax errors
    - Column not found in dataset
    - Type mismatch in operations
    - Division by zero or math errors
    - Memory limit exceeded during execution

    Recovery:
    - User should review and clarify the transformation request
    - Check that column names are correct
    - Verify data types are compatible

    Attributes:
        dataset_id: Identifier of the dataset being transformed
        instruction: Original transformation instruction
        error_details: Specific error from execution

    Example:
        >>> raise TransformationError(
        ...     "Column 'sales_amount' not found in dataset",
        ...     dataset_id="ds-123",
        ...     instruction="Calculate total sales_amount",
        ...     available_columns=["revenue", "date", "region"]
        ... )
    """

    def __init__(
        self,
        message: str,
        dataset_id: Optional[str] = None,
        instruction: Optional[str] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="DF-XFRM-001",
            suggestion="Review the transformation request for typos or invalid operations. Check that all referenced columns exist in the dataset.",
            dataset_id=dataset_id,
            instruction=instruction,
            **context,
        )


# ============================================================================
# Conversation Management Exceptions
# ============================================================================


class ConversationError(ProxyError):
    """Base exception for conversation management errors.

    Raised when any error occurs related to conversation or session management.
    Specific conversation error types inherit from this class.
    """

    pass


class IntentParsingError(ConversationError):
    """Failed to parse user intent from natural language.

    Raised when:
    - LLM returns unparseable response
    - User request is ambiguous (confidence <0.5)
    - Contradictory instructions detected
    - Missing required information

    Recovery:
    - Ask user for clarification
    - Provide example of clear request
    - Break down complex requests into steps

    Attributes:
        user_input: Original user input
        confidence: Parsing confidence score (0-1)

    Example:
        >>> raise IntentParsingError(
        ...     "Unable to determine chart type from request",
        ...     user_input="Show me the data",
        ...     confidence=0.3
        ... )
    """

    def __init__(
        self,
        message: str,
        user_input: Optional[str] = None,
        confidence: Optional[float] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="CONV-INTENT-001",
            suggestion="Please rephrase your request more specifically. For example: 'Create a bar chart showing revenue by region'.",
            user_input=user_input,
            confidence=confidence,
            **context,
        )


class ContextError(ConversationError):
    """Error in context or session management.

    Raised when:
    - Session ID not found or expired
    - Context window overflow (>20 messages)
    - Current dataset required but not loaded
    - Invalid state transition

    Recovery:
    - Create new session if expired
    - Load dataset before transformation
    - Automatic context summarization if window overflowed

    Attributes:
        session_id: Session identifier
        reason: Specific reason for context error

    Example:
        >>> raise ContextError(
        ...     "Session expired after 30 minutes of inactivity",
        ...     session_id="sess-abc123",
        ...     reason="timeout"
        ... )
    """

    def __init__(
        self,
        message: str,
        session_id: Optional[str] = None,
        reason: Optional[str] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="CONV-CTX-001",
            suggestion="Start a new session and reload your dataset if needed. Use '/help' for session management commands.",
            session_id=session_id,
            reason=reason,
            **context,
        )


# ============================================================================
# System Configuration Exceptions
# ============================================================================


class ConfigurationError(ProxyError):
    """Configuration validation or loading error.

    Raised when:
    - Configuration file missing or invalid
    - Required setting not provided
    - Value out of valid range
    - Type mismatch (string where int expected)
    - Environment variable not set

    Recovery:
    - Fix configuration file
    - Set required environment variables
    - Use valid values within specified ranges

    Attributes:
        config_key: Configuration key that failed
        invalid_value: The invalid value provided
        valid_range: Valid range or options

    Example:
        >>> raise ConfigurationError(
        ...     "pool_size must be between 2 and 8",
        ...     config_key="cli_pool.pool_size",
        ...     invalid_value=0,
        ...     valid_range="2-8"
        ... )
    """

    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
        invalid_value: Any = None,
        valid_range: Optional[str] = None,
        **context: Any,
    ) -> None:
        suggestion_parts = ["Check your configuration file (config/config.yaml) or environment variables."]
        if config_key and valid_range:
            suggestion_parts.append(f"'{config_key}' must be: {valid_range}")

        super().__init__(
            message=message,
            code="CFG-001",
            suggestion=" ".join(suggestion_parts),
            config_key=config_key,
            invalid_value=invalid_value,
            valid_range=valid_range,
            **context,
        )


# ============================================================================
# Circuit Breaker Exception
# ============================================================================


class CircuitBreakerOpen(ProxyError):
    """Circuit breaker is open, refusing requests.

    Raised when:
    - 5 consecutive failures detected
    - Error rate >50% in 60s window
    - Manual circuit trip (admin action)

    Recovery:
    - Automatic fallback to Anthropic API
    - Circuit attempts to close after timeout (60s)
    - Manual reset available

    State Transitions:
    - CLOSED → OPEN (after 5 failures)
    - OPEN → HALF-OPEN (after 60s)
    - HALF-OPEN → CLOSED (after 2 successes)
    - HALF-OPEN → OPEN (after 1 failure)

    Attributes:
        failure_count: Number of consecutive failures
        error_rate: Current error rate (0-1)
        reset_timeout: Seconds until half-open attempt

    Example:
        >>> raise CircuitBreakerOpen(
        ...     "CLI pool circuit breaker open due to high failure rate",
        ...     failure_count=5,
        ...     error_rate=0.8,
        ...     reset_timeout=60
        ... )
    """

    def __init__(
        self,
        message: str,
        failure_count: Optional[int] = None,
        error_rate: Optional[float] = None,
        reset_timeout: Optional[int] = None,
        **context: Any,
    ) -> None:
        super().__init__(
            message=message,
            code="CB-001",
            suggestion="The system is experiencing issues. Your request will be processed using the cloud API. The circuit breaker will automatically attempt to recover.",
            failure_count=failure_count,
            error_rate=error_rate,
            reset_timeout=reset_timeout,
            **context,
        )
