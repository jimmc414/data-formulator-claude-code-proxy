"""
Prometheus metrics for monitoring the Claude Code Data Formulator Proxy.

This module defines all Prometheus metrics for tracking:
- HTTP request rates, latency, and status codes
- CLI pool utilization and performance
- Data Formulator API interactions
- System resource usage

Usage:
    from src.monitoring.metrics import (
        http_requests_total,
        cli_pool_workers_available,
        record_http_request,
        record_cli_request
    )

    # Record HTTP request
    with record_http_request("/api/transform", "POST"):
        # Process request
        pass

    # Update CLI pool metrics
    cli_pool_workers_available.set(3)
"""

from contextlib import contextmanager
from time import time
from typing import Any, Generator

from prometheus_client import Counter, Gauge, Histogram

# ============================================================================
# HTTP Request Metrics
# ============================================================================

http_requests_total = Counter(
    "http_requests_total",
    "Total number of HTTP requests processed",
    ["endpoint", "method", "status_code"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint", "method"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

http_request_size_bytes = Histogram(
    "http_request_size_bytes",
    "HTTP request size in bytes",
    ["endpoint", "method"],
    buckets=(100, 1000, 10000, 100000, 1000000),
)

http_response_size_bytes = Histogram(
    "http_response_size_bytes",
    "HTTP response size in bytes",
    ["endpoint", "method"],
    buckets=(100, 1000, 10000, 100000, 1000000, 10000000),
)

# ============================================================================
# CLI Pool Metrics
# ============================================================================

cli_pool_workers_total = Gauge(
    "cli_pool_workers_total",
    "Total number of CLI workers in the pool",
)

cli_pool_workers_available = Gauge(
    "cli_pool_workers_available",
    "Number of available (idle) CLI workers",
)

cli_pool_workers_busy = Gauge(
    "cli_pool_workers_busy",
    "Number of busy (processing) CLI workers",
)

cli_pool_queue_depth = Gauge(
    "cli_pool_queue_depth",
    "Number of requests waiting in the queue",
)

cli_pool_requests_total = Counter(
    "cli_pool_requests_total",
    "Total number of CLI pool requests",
    ["status"],  # success, error, timeout
)

cli_pool_request_duration_seconds = Histogram(
    "cli_pool_request_duration_seconds",
    "CLI request processing time in seconds",
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0, 60.0),
)

cli_pool_worker_restarts_total = Counter(
    "cli_pool_worker_restarts_total",
    "Total number of CLI worker restarts",
    ["reason"],  # crash, timeout, health_check_failure
)

# ============================================================================
# Data Formulator API Metrics
# ============================================================================

df_api_requests_total = Counter(
    "df_api_requests_total",
    "Total number of Data Formulator API requests",
    ["endpoint", "method", "status_code"],
)

df_api_request_duration_seconds = Histogram(
    "df_api_request_duration_seconds",
    "Data Formulator API request latency in seconds",
    ["endpoint", "method"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0),
)

df_transformations_total = Counter(
    "df_transformations_total",
    "Total number of data transformations",
    ["success"],  # true, false
)

df_transformation_duration_seconds = Histogram(
    "df_transformation_duration_seconds",
    "Data transformation execution time in seconds",
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0),
)

df_visualization_generations_total = Counter(
    "df_visualization_generations_total",
    "Total number of visualizations generated",
    ["chart_type"],  # bar, line, scatter, etc.
)

# ============================================================================
# Conversation Management Metrics
# ============================================================================

conversation_sessions_active = Gauge(
    "conversation_sessions_active",
    "Number of active conversation sessions",
)

conversation_messages_total = Counter(
    "conversation_messages_total",
    "Total number of conversation messages",
    ["role"],  # user, assistant
)

conversation_intent_parsing_duration_seconds = Histogram(
    "conversation_intent_parsing_duration_seconds",
    "Intent parsing time in seconds",
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0),
)

conversation_intent_confidence = Histogram(
    "conversation_intent_confidence",
    "Intent parsing confidence score",
    buckets=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
)

# ============================================================================
# System Resource Metrics
# ============================================================================

process_cpu_usage_percent = Gauge(
    "process_cpu_usage_percent",
    "CPU usage percentage of the main process",
)

process_memory_usage_bytes = Gauge(
    "process_memory_usage_bytes",
    "Memory usage in bytes of the main process",
)

process_open_file_descriptors = Gauge(
    "process_open_file_descriptors",
    "Number of open file descriptors",
)

# ============================================================================
# Circuit Breaker Metrics
# ============================================================================

circuit_breaker_state = Gauge(
    "circuit_breaker_state",
    "Circuit breaker state (0=closed, 1=open, 2=half-open)",
)

circuit_breaker_failures_total = Counter(
    "circuit_breaker_failures_total",
    "Total number of circuit breaker failures",
)

circuit_breaker_fallback_requests_total = Counter(
    "circuit_breaker_fallback_requests_total",
    "Total number of requests routed to fallback API",
)

# ============================================================================
# Helper Functions
# ============================================================================


@contextmanager
def record_http_request(
    endpoint: str, method: str, status_code: int = 200
) -> Generator[None, None, None]:
    """
    Context manager to record HTTP request metrics.

    Automatically tracks request duration and counts.

    Args:
        endpoint: API endpoint path
        method: HTTP method (GET, POST, etc.)
        status_code: HTTP status code (default 200)

    Yields:
        None

    Example:
        >>> with record_http_request("/api/transform", "POST", 200):
        ...     # Process request
        ...     pass
    """
    start_time = time()
    try:
        yield
    finally:
        duration = time() - start_time
        http_request_duration_seconds.labels(endpoint=endpoint, method=method).observe(
            duration
        )
        http_requests_total.labels(
            endpoint=endpoint, method=method, status_code=str(status_code)
        ).inc()


@contextmanager
def record_cli_request(
    success: bool = True,
) -> Generator[None, None, None]:
    """
    Context manager to record CLI pool request metrics.

    Automatically tracks request duration and outcomes.

    Args:
        success: Whether the request succeeded

    Yields:
        None

    Example:
        >>> with record_cli_request(success=True):
        ...     # Process CLI request
        ...     pass
    """
    start_time = time()
    try:
        yield
    finally:
        duration = time() - start_time
        cli_pool_request_duration_seconds.observe(duration)
        status = "success" if success else "error"
        cli_pool_requests_total.labels(status=status).inc()


@contextmanager
def record_df_api_request(
    endpoint: str, method: str, status_code: int = 200
) -> Generator[None, None, None]:
    """
    Context manager to record Data Formulator API request metrics.

    Args:
        endpoint: API endpoint path
        method: HTTP method
        status_code: HTTP status code

    Yields:
        None

    Example:
        >>> with record_df_api_request("/api/transform", "POST", 200):
        ...     # Make API request
        ...     pass
    """
    start_time = time()
    try:
        yield
    finally:
        duration = time() - start_time
        df_api_request_duration_seconds.labels(endpoint=endpoint, method=method).observe(
            duration
        )
        df_api_requests_total.labels(
            endpoint=endpoint, method=method, status_code=str(status_code)
        ).inc()


def update_system_metrics() -> None:
    """
    Update system resource metrics (CPU, memory, file descriptors).

    Should be called periodically (e.g., every 10 seconds) to update
    system resource gauges.

    Example:
        >>> update_system_metrics()
    """
    import psutil

    # Get current process
    process = psutil.Process()

    # Update CPU usage (percentage)
    process_cpu_usage_percent.set(process.cpu_percent())

    # Update memory usage (bytes)
    process_memory_usage_bytes.set(process.memory_info().rss)

    # Update file descriptor count
    try:
        process_open_file_descriptors.set(process.num_fds())
    except AttributeError:
        # num_fds() not available on Windows
        pass
