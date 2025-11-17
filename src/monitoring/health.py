"""
Health check endpoints for the Claude Code Data Formulator Proxy.

This module provides health check functions for monitoring system health:
- Liveness probe: Is the process responding?
- Readiness probe: Is the system ready to accept requests?
- Deep health check: Detailed component health status

Health Check Types:
1. **Liveness** (`/health/live`):
   - Quick check that process is running
   - Should always return 200 if process is alive
   - Used by orchestrators to restart crashed processes

2. **Readiness** (`/health/ready`):
   - Checks if system can handle requests
   - Validates: CLI pool availability, DF backend connectivity, queue depth
   - Returns 503 if not ready (e.g., during startup, overload)

3. **Deep** (`/health/deep`):
   - Comprehensive health check of all components
   - Returns detailed status for each subsystem
   - Includes: CLI workers, DF backend, memory, queue status

Usage:
    from src.monitoring.health import (
        liveness_check,
        readiness_check,
        deep_health_check
    )

    # Liveness probe
    result = liveness_check()
    # Returns: {"status": "ok"}

    # Readiness probe
    result = readiness_check(cli_pool_manager, df_client)
    # Returns: {"status": "ready"} or {"status": "not_ready", "reason": "..."}

    # Deep health check
    result = deep_health_check(cli_pool_manager, df_client)
    # Returns detailed health status
"""

import asyncio
from typing import Any

import httpx


# ============================================================================
# Health Check Results
# ============================================================================


class HealthStatus:
    """Health check status codes."""

    OK = "ok"
    READY = "ready"
    NOT_READY = "not_ready"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


# ============================================================================
# Liveness Probe
# ============================================================================


def liveness_check() -> dict[str, str]:
    """
    Liveness probe - check if the process is alive and responding.

    This is a simple check that the process is running. It should
    always return OK unless the process is completely hung.

    Returns:
        Dictionary with status "ok"

    Example:
        >>> result = liveness_check()
        >>> assert result["status"] == "ok"
    """
    return {"status": HealthStatus.OK}


# ============================================================================
# Readiness Probe
# ============================================================================


async def readiness_check(
    cli_pool_manager: Any | None = None,
    df_client: Any | None = None,
    max_queue_depth: int = 20,
) -> dict[str, Any]:
    """
    Readiness probe - check if the system is ready to accept requests.

    Checks:
    1. CLI pool has at least one available worker
    2. Data Formulator backend is reachable
    3. Request queue depth is below threshold

    Args:
        cli_pool_manager: CLI pool manager instance (optional)
        df_client: Data Formulator client instance (optional)
        max_queue_depth: Maximum acceptable queue depth (default 20)

    Returns:
        Dictionary with status and optional reason:
        - {"status": "ready"} if all checks pass
        - {"status": "not_ready", "reason": "...", "checks": {...}} if any check fails

    Example:
        >>> result = await readiness_check(pool, client)
        >>> if result["status"] == "ready":
        ...     # Process requests
        ...     pass
    """
    checks = {}
    reasons = []

    # Check CLI pool availability
    if cli_pool_manager is not None:
        try:
            available = await cli_pool_manager.get_available_workers()
            checks["cli_pool_available"] = len(available) > 0
            if len(available) == 0:
                reasons.append("No CLI workers available")
        except Exception as e:
            checks["cli_pool_available"] = False
            reasons.append(f"CLI pool check failed: {str(e)}")
    else:
        checks["cli_pool_available"] = True  # Assume OK if not provided

    # Check Data Formulator connectivity
    if df_client is not None:
        try:
            is_healthy = await check_df_backend_health(df_client)
            checks["df_backend_reachable"] = is_healthy
            if not is_healthy:
                reasons.append("Data Formulator backend not reachable")
        except Exception as e:
            checks["df_backend_reachable"] = False
            reasons.append(f"DF backend check failed: {str(e)}")
    else:
        checks["df_backend_reachable"] = True  # Assume OK if not provided

    # Check queue depth
    if cli_pool_manager is not None:
        try:
            queue_depth = await cli_pool_manager.get_queue_depth()
            checks["queue_depth_ok"] = queue_depth < max_queue_depth
            if queue_depth >= max_queue_depth:
                reasons.append(f"Queue depth too high: {queue_depth}/{max_queue_depth}")
        except Exception as e:
            checks["queue_depth_ok"] = False
            reasons.append(f"Queue depth check failed: {str(e)}")
    else:
        checks["queue_depth_ok"] = True  # Assume OK if not provided

    # Determine overall status
    if all(checks.values()):
        return {"status": HealthStatus.READY}
    else:
        return {
            "status": HealthStatus.NOT_READY,
            "reason": "; ".join(reasons),
            "checks": checks,
        }


# ============================================================================
# Deep Health Check
# ============================================================================


async def deep_health_check(
    cli_pool_manager: Any | None = None,
    df_client: Any | None = None,
) -> dict[str, Any]:
    """
    Deep health check - comprehensive status of all components.

    Provides detailed health information for:
    - CLI worker pool (count, status, health)
    - Data Formulator backend (connectivity, latency)
    - System resources (memory, file descriptors)
    - Request queue status

    Args:
        cli_pool_manager: CLI pool manager instance (optional)
        df_client: Data Formulator client instance (optional)

    Returns:
        Dictionary with detailed component health:
        {
            "status": "ok" | "degraded" | "unhealthy",
            "components": {
                "cli_pool": {...},
                "df_backend": {...},
                "system": {...},
                "queue": {...}
            }
        }

    Example:
        >>> result = await deep_health_check(pool, client)
        >>> print(result["components"]["cli_pool"]["workers_available"])
        3
    """
    components: dict[str, Any] = {}
    overall_status = HealthStatus.OK

    # CLI Pool Health
    if cli_pool_manager is not None:
        try:
            cli_health = await check_cli_pool_health(cli_pool_manager)
            components["cli_pool"] = cli_health

            if cli_health["workers_available"] == 0:
                overall_status = HealthStatus.DEGRADED
            if cli_health.get("unhealthy_workers", 0) > 0:
                overall_status = HealthStatus.DEGRADED
        except Exception as e:
            components["cli_pool"] = {"status": "error", "error": str(e)}
            overall_status = HealthStatus.UNHEALTHY
    else:
        components["cli_pool"] = {"status": "not_configured"}

    # Data Formulator Backend Health
    if df_client is not None:
        try:
            df_health = await check_df_backend_detailed(df_client)
            components["df_backend"] = df_health

            if not df_health["reachable"]:
                overall_status = HealthStatus.DEGRADED
        except Exception as e:
            components["df_backend"] = {"status": "error", "error": str(e)}
            overall_status = HealthStatus.DEGRADED
    else:
        components["df_backend"] = {"status": "not_configured"}

    # System Resource Health
    try:
        system_health = check_system_resources()
        components["system"] = system_health

        if system_health.get("memory_usage_percent", 0) > 90:
            overall_status = HealthStatus.DEGRADED
    except Exception as e:
        components["system"] = {"status": "error", "error": str(e)}

    # Queue Status
    if cli_pool_manager is not None:
        try:
            queue_health = await check_queue_health(cli_pool_manager)
            components["queue"] = queue_health

            if queue_health.get("depth", 0) > 50:
                overall_status = HealthStatus.DEGRADED
        except Exception as e:
            components["queue"] = {"status": "error", "error": str(e)}
    else:
        components["queue"] = {"status": "not_configured"}

    return {"status": overall_status, "components": components}


# ============================================================================
# Component-Specific Health Checks
# ============================================================================


async def check_cli_pool_health(cli_pool_manager: Any) -> dict[str, Any]:
    """
    Check CLI worker pool health.

    Returns:
        Dictionary with worker counts and health status
    """
    workers_total = await cli_pool_manager.get_worker_count()
    workers_available = len(await cli_pool_manager.get_available_workers())
    workers_busy = workers_total - workers_available

    # Check individual worker health
    unhealthy_workers = 0
    for worker in await cli_pool_manager.get_all_workers():
        if not await worker.is_healthy():
            unhealthy_workers += 1

    return {
        "status": "ok" if workers_available > 0 else "degraded",
        "workers_total": workers_total,
        "workers_available": workers_available,
        "workers_busy": workers_busy,
        "unhealthy_workers": unhealthy_workers,
    }


async def check_df_backend_health(df_client: Any) -> bool:
    """
    Quick check if Data Formulator backend is reachable.

    Args:
        df_client: Data Formulator client instance

    Returns:
        True if backend is reachable, False otherwise
    """
    try:
        base_url = df_client.base_url
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{base_url}/api/hello")
            return response.status_code == 200
    except Exception:
        return False


async def check_df_backend_detailed(df_client: Any) -> dict[str, Any]:
    """
    Detailed health check of Data Formulator backend.

    Args:
        df_client: Data Formulator client instance

    Returns:
        Dictionary with connectivity status and latency
    """
    import time

    try:
        base_url = df_client.base_url
        start_time = time.time()

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{base_url}/api/hello")

        latency_ms = (time.time() - start_time) * 1000

        return {
            "status": "ok",
            "reachable": True,
            "latency_ms": round(latency_ms, 2),
            "status_code": response.status_code,
        }
    except Exception as e:
        return {
            "status": "error",
            "reachable": False,
            "error": str(e),
        }


def check_system_resources() -> dict[str, Any]:
    """
    Check system resource usage (CPU, memory, file descriptors).

    Returns:
        Dictionary with resource usage metrics
    """
    try:
        import psutil

        process = psutil.Process()

        memory_info = process.memory_info()
        memory_percent = process.memory_percent()

        result: dict[str, Any] = {
            "status": "ok",
            "cpu_percent": round(process.cpu_percent(), 2),
            "memory_usage_bytes": memory_info.rss,
            "memory_usage_percent": round(memory_percent, 2),
        }

        # File descriptors (Unix only)
        try:
            result["open_file_descriptors"] = process.num_fds()
        except AttributeError:
            # Not available on Windows
            pass

        return result
    except ImportError:
        # psutil not installed
        return {
            "status": "unavailable",
            "message": "psutil not installed - system metrics unavailable",
        }


async def check_queue_health(cli_pool_manager: Any) -> dict[str, Any]:
    """
    Check request queue health and statistics.

    Args:
        cli_pool_manager: CLI pool manager instance

    Returns:
        Dictionary with queue statistics
    """
    queue_depth = await cli_pool_manager.get_queue_depth()
    max_queue_size = cli_pool_manager.max_queue_size

    return {
        "status": "ok" if queue_depth < max_queue_size * 0.8 else "degraded",
        "depth": queue_depth,
        "max_size": max_queue_size,
        "utilization_percent": round((queue_depth / max_queue_size) * 100, 2)
        if max_queue_size > 0
        else 0,
    }
