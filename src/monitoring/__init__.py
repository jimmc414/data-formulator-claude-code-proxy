"""
Monitoring and health check module for Claude Code Data Formulator Proxy.

This module provides:
- Prometheus metrics for monitoring system performance
- Health check endpoints for liveness and readiness probes
- System resource monitoring

Public API:
    # Metrics
    from src.monitoring import (
        http_requests_total,
        cli_pool_workers_available,
        df_api_requests_total,
        record_http_request,
        record_cli_request,
        update_system_metrics
    )

    # Health Checks
    from src.monitoring import (
        liveness_check,
        readiness_check,
        deep_health_check,
        HealthStatus
    )
"""

# Import metrics
from src.monitoring.metrics import (
    circuit_breaker_failures_total,
    circuit_breaker_fallback_requests_total,
    circuit_breaker_state,
    cli_pool_queue_depth,
    cli_pool_request_duration_seconds,
    cli_pool_requests_total,
    cli_pool_worker_restarts_total,
    cli_pool_workers_available,
    cli_pool_workers_busy,
    cli_pool_workers_total,
    conversation_intent_confidence,
    conversation_intent_parsing_duration_seconds,
    conversation_messages_total,
    conversation_sessions_active,
    df_api_request_duration_seconds,
    df_api_requests_total,
    df_transformation_duration_seconds,
    df_transformations_total,
    df_visualization_generations_total,
    http_request_duration_seconds,
    http_request_size_bytes,
    http_requests_total,
    http_response_size_bytes,
    process_cpu_usage_percent,
    process_memory_usage_bytes,
    process_open_file_descriptors,
    record_cli_request,
    record_df_api_request,
    record_http_request,
    update_system_metrics,
)

# Import health checks
from src.monitoring.health import (
    HealthStatus,
    deep_health_check,
    liveness_check,
    readiness_check,
)

__all__ = [
    # Metrics - HTTP
    "http_requests_total",
    "http_request_duration_seconds",
    "http_request_size_bytes",
    "http_response_size_bytes",
    # Metrics - CLI Pool
    "cli_pool_workers_total",
    "cli_pool_workers_available",
    "cli_pool_workers_busy",
    "cli_pool_queue_depth",
    "cli_pool_requests_total",
    "cli_pool_request_duration_seconds",
    "cli_pool_worker_restarts_total",
    # Metrics - Data Formulator
    "df_api_requests_total",
    "df_api_request_duration_seconds",
    "df_transformations_total",
    "df_transformation_duration_seconds",
    "df_visualization_generations_total",
    # Metrics - Conversation
    "conversation_sessions_active",
    "conversation_messages_total",
    "conversation_intent_parsing_duration_seconds",
    "conversation_intent_confidence",
    # Metrics - System
    "process_cpu_usage_percent",
    "process_memory_usage_bytes",
    "process_open_file_descriptors",
    # Metrics - Circuit Breaker
    "circuit_breaker_state",
    "circuit_breaker_failures_total",
    "circuit_breaker_fallback_requests_total",
    # Helper functions
    "record_http_request",
    "record_cli_request",
    "record_df_api_request",
    "update_system_metrics",
    # Health checks
    "HealthStatus",
    "liveness_check",
    "readiness_check",
    "deep_health_check",
]
