"""
Shared test fixtures for Claude Code as Data Formulator Proxy.

This module provides pytest fixtures that can be used across all test modules:
- Configuration fixtures (mock configs for all subsystems)
- Mock objects (CLI processes, HTTP clients)
- Sample data (datasets, intents, transformations)
- Temporary resources (files, directories)

Usage:
    def test_something(cli_pool_config, mock_cli_process):
        # Fixtures are automatically injected
        assert cli_pool_config.pool_size == 4
"""

import asyncio
import tempfile
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, Mock

import pytest

from src.utils.config import (
    CLIPoolConfig,
    Config,
    DataFormulatorConfig,
    FallbackConfig,
    LoggingConfig,
    MonitoringConfig,
)

# ============================================================================
# Configuration Fixtures
# ============================================================================


@pytest.fixture
def cli_pool_config() -> CLIPoolConfig:
    """Provide standard CLI pool configuration for tests.

    Returns:
        CLIPoolConfig with test-friendly defaults
    """
    return CLIPoolConfig(
        pool_size=4,
        timeout=30,
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        health_check_interval=60,
        max_retries=2,
    )


@pytest.fixture
def data_formulator_config() -> DataFormulatorConfig:
    """Provide standard Data Formulator configuration for tests.

    Returns:
        DataFormulatorConfig with test-friendly defaults
    """
    return DataFormulatorConfig(
        base_url="http://localhost:5000",
        timeout=30,
        max_connections=5,
        retry_attempts=3,
    )


@pytest.fixture
def fallback_config() -> FallbackConfig:
    """Provide standard fallback configuration for tests.

    Returns:
        FallbackConfig with test-friendly defaults
    """
    return FallbackConfig(
        enabled=True,
        api_key=None,  # Will be mocked in tests
        failure_threshold=5,
        reset_timeout=60,
    )


@pytest.fixture
def logging_config() -> LoggingConfig:
    """Provide standard logging configuration for tests.

    Returns:
        LoggingConfig with test-friendly defaults
    """
    return LoggingConfig(
        level="DEBUG",
        format="console",
        file=None,  # No file logging in tests
        max_size_mb=100,
    )


@pytest.fixture
def monitoring_config() -> MonitoringConfig:
    """Provide standard monitoring configuration for tests.

    Returns:
        MonitoringConfig with test-friendly defaults
    """
    return MonitoringConfig(
        enabled=True,
        port=9090,
        path="/metrics",
    )


@pytest.fixture
def test_config(
    cli_pool_config: CLIPoolConfig,
    data_formulator_config: DataFormulatorConfig,
    fallback_config: FallbackConfig,
    logging_config: LoggingConfig,
    monitoring_config: MonitoringConfig,
) -> Config:
    """Provide complete test configuration.

    Returns:
        Full Config object with all subsystems configured for testing
    """
    return Config(
        environment="staging",
        debug=True,
        session_timeout_minutes=30,
        max_dataset_rows=100000,
        cli_pool=cli_pool_config,
        data_formulator=data_formulator_config,
        fallback=fallback_config,
        logging=logging_config,
        monitoring=monitoring_config,
    )


# ============================================================================
# Temporary Resource Fixtures
# ============================================================================


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Provide temporary directory for test files.

    Yields:
        Path to temporary directory (automatically cleaned up)
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_config_file(temp_dir: Path) -> Path:
    """Provide temporary YAML config file for testing.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to temporary config.yaml file
    """
    config_file = temp_dir / "config.yaml"
    config_file.write_text(
        """
environment: staging
debug: true

cli_pool:
  pool_size: 4
  timeout: 30
  model: claude-sonnet-4-20250514

data_formulator:
  base_url: http://localhost:5000
  timeout: 30

logging:
  level: DEBUG
  format: console
"""
    )
    return config_file


@pytest.fixture
def temp_log_file(temp_dir: Path) -> Path:
    """Provide temporary log file for testing.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to temporary log file
    """
    log_file = temp_dir / "test.log"
    log_file.touch()
    return log_file


# ============================================================================
# Mock Object Fixtures
# ============================================================================


@pytest.fixture
def mock_cli_process() -> Mock:
    """Provide mock CLI subprocess for testing.

    Returns:
        Mock object simulating asyncio.subprocess.Process
    """
    process = Mock()
    process.pid = 12345
    process.returncode = None
    process.communicate = AsyncMock(return_value=(b"", b""))
    process.wait = AsyncMock(return_value=0)
    process.terminate = Mock()
    process.kill = Mock()

    # Mock stdin/stdout/stderr
    process.stdin = Mock()
    process.stdin.write = Mock()
    process.stdin.drain = AsyncMock()
    process.stdin.close = Mock()

    process.stdout = Mock()
    process.stdout.readline = AsyncMock(return_value=b'{"response": "test"}\n')

    process.stderr = Mock()
    process.stderr.readline = AsyncMock(return_value=b"")

    return process


@pytest.fixture
def mock_http_client() -> AsyncMock:
    """Provide mock HTTP client for testing.

    Returns:
        AsyncMock simulating httpx.AsyncClient
    """
    client = AsyncMock()

    # Mock successful response
    response = Mock()
    response.status_code = 200
    response.json = Mock(return_value={"status": "ok"})
    response.text = "OK"
    response.raise_for_status = Mock()

    client.get = AsyncMock(return_value=response)
    client.post = AsyncMock(return_value=response)
    client.put = AsyncMock(return_value=response)
    client.delete = AsyncMock(return_value=response)

    return client


# ============================================================================
# Sample Data Fixtures
# ============================================================================


@pytest.fixture
def sample_dataset_metadata() -> dict[str, Any]:
    """Provide sample dataset metadata for testing.

    Returns:
        Dictionary with dataset metadata (schema, statistics, etc.)
    """
    return {
        "id": "dataset-123",
        "name": "sales_data.csv",
        "rows": 1000,
        "columns": [
            {"name": "date", "type": "datetime", "nullable": False},
            {"name": "product", "type": "string", "nullable": False},
            {"name": "revenue", "type": "float", "nullable": False},
            {"name": "quantity", "type": "int", "nullable": False},
            {"name": "region", "type": "string", "nullable": True},
        ],
        "statistics": {
            "revenue": {"min": 10.5, "max": 999.9, "mean": 123.45, "median": 100.0},
            "quantity": {"min": 1, "max": 100, "mean": 25, "median": 20},
        },
        "sample_rows": [
            {
                "date": "2024-01-01",
                "product": "Widget A",
                "revenue": 150.0,
                "quantity": 30,
                "region": "North",
            },
            {
                "date": "2024-01-02",
                "product": "Widget B",
                "revenue": 200.0,
                "quantity": 40,
                "region": "South",
            },
        ],
    }


@pytest.fixture
def sample_intent() -> dict[str, Any]:
    """Provide sample user intent for testing.

    Returns:
        Dictionary with parsed user intent
    """
    return {
        "type": "create_visualization",
        "chart_type": "bar",
        "x_field": "region",
        "y_field": "revenue",
        "aggregation": "sum",
        "filters": [],
        "sort": {"field": "revenue", "order": "desc"},
        "confidence": 0.95,
    }


@pytest.fixture
def sample_transformation() -> dict[str, Any]:
    """Provide sample data transformation for testing.

    Returns:
        Dictionary with transformation instructions
    """
    return {
        "id": "transform-456",
        "dataset_id": "dataset-123",
        "instruction": "Calculate total revenue by region",
        "generated_code": "df.groupby('region')['revenue'].sum().reset_index()",
        "output_schema": [
            {"name": "region", "type": "string"},
            {"name": "revenue", "type": "float"},
        ],
    }


@pytest.fixture
def sample_vega_lite_spec() -> dict[str, Any]:
    """Provide sample Vega-Lite visualization spec for testing.

    Returns:
        Dictionary with Vega-Lite spec
    """
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "description": "Revenue by region",
        "data": {"values": []},
        "mark": "bar",
        "encoding": {
            "x": {"field": "region", "type": "nominal", "title": "Region"},
            "y": {"field": "revenue", "type": "quantitative", "title": "Total Revenue"},
        },
        "width": 400,
        "height": 300,
    }


# ============================================================================
# Event Loop Fixtures (for async tests)
# ============================================================================


@pytest.fixture(scope="session")
def event_loop_policy():
    """Set event loop policy for the test session.

    Returns:
        Event loop policy for async tests
    """
    return asyncio.get_event_loop_policy()


@pytest.fixture
async def async_cleanup():
    """Provide async cleanup after tests.

    Yields control to test, then ensures cleanup of any pending tasks.
    """
    yield
    # Clean up any pending tasks
    tasks = [task for task in asyncio.all_tasks() if not task.done()]
    for task in tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


# ============================================================================
# Session State Fixtures
# ============================================================================


@pytest.fixture
def sample_session_state() -> dict[str, Any]:
    """Provide sample conversation session state for testing.

    Returns:
        Dictionary with session state
    """
    return {
        "session_id": "session-789",
        "user_id": "user-123",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:05:00Z",
        "current_dataset_id": "dataset-123",
        "conversation_history": [
            {"role": "user", "content": "Load sales_data.csv"},
            {"role": "assistant", "content": "Dataset loaded successfully. 1000 rows."},
            {"role": "user", "content": "Show revenue by region"},
        ],
        "context": {
            "datasets": {"dataset-123": {"name": "sales_data.csv", "rows": 1000}},
            "last_visualization_id": None,
        },
    }


# ============================================================================
# Error Simulation Fixtures
# ============================================================================


@pytest.fixture
def mock_cli_process_with_error() -> Mock:
    """Provide mock CLI process that simulates errors.

    Returns:
        Mock process that raises errors on operations
    """
    process = Mock()
    process.pid = 12345
    process.returncode = 1
    process.communicate = AsyncMock(return_value=(b"", b"Error: Authentication failed\n"))
    process.wait = AsyncMock(return_value=1)
    process.terminate = Mock()
    process.kill = Mock()

    return process


@pytest.fixture
def mock_http_client_with_error() -> AsyncMock:
    """Provide mock HTTP client that simulates API errors.

    Returns:
        AsyncMock that raises HTTP errors
    """
    import httpx

    client = AsyncMock()

    # Mock error response
    def raise_http_error(*args, **kwargs):
        raise httpx.HTTPStatusError(
            "Internal Server Error",
            request=Mock(url="http://localhost:5000/api/transform"),
            response=Mock(status_code=500, text="Internal Server Error"),
        )

    client.post = AsyncMock(side_effect=raise_http_error)

    return client


# ============================================================================
# CLI Pool Testing Fixtures
# ============================================================================


@pytest.fixture
def mock_subprocess() -> AsyncMock:
    """Provide comprehensive mock subprocess for CLIProcess testing.

    Returns:
        AsyncMock simulating asyncio.subprocess.Process with full I/O mocking
    """
    process = AsyncMock()
    process.pid = 12345
    process.returncode = None  # Alive by default

    # Mock stdin
    process.stdin = AsyncMock()
    process.stdin.write = Mock()
    process.stdin.drain = AsyncMock()
    process.stdin.close = Mock()
    process.stdin.is_closing = Mock(return_value=False)

    # Mock stdout
    process.stdout = AsyncMock()
    process.stdout.readline = AsyncMock(return_value=b'{"response": "test"}\n')
    process.stdout.read = AsyncMock(return_value=b'{"response": "test"}\n')
    process.stdout.at_eof = Mock(return_value=False)
    process.stdout.feed_eof = Mock()

    # Mock stderr
    process.stderr = AsyncMock()
    process.stderr.read = AsyncMock(return_value=b"")
    process.stderr.readline = AsyncMock(return_value=b"")
    process.stderr.at_eof = Mock(return_value=False)
    process.stderr.feed_eof = Mock()

    # Mock process control
    process.terminate = Mock()
    process.kill = Mock()
    process.wait = AsyncMock(return_value=0)
    process.poll = Mock(return_value=None)  # None = still running

    return process


@pytest.fixture
def mock_create_subprocess(mock_subprocess: AsyncMock, monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    """Monkeypatch asyncio.create_subprocess_exec to return mock subprocess.

    Args:
        mock_subprocess: The mock subprocess to return
        monkeypatch: Pytest monkeypatch fixture

    Returns:
        The mock subprocess (for convenience)
    """

    async def _create(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", _create)
    return mock_subprocess


@pytest.fixture
def fast_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    """Mock asyncio.sleep to make tests run faster.

    Args:
        monkeypatch: Pytest monkeypatch fixture
    """
    # Save reference to original sleep before patching
    original_sleep = asyncio.sleep

    async def _fast_sleep(seconds: float) -> None:
        # Use original sleep for minimal time instead of actual duration
        await original_sleep(0.001)

    monkeypatch.setattr("asyncio.sleep", _fast_sleep)


@pytest.fixture
def mock_metrics(monkeypatch: pytest.MonkeyPatch) -> dict[str, Mock]:
    """Mock Prometheus metrics for CLIPoolManager testing.

    Args:
        monkeypatch: Pytest monkeypatch fixture

    Returns:
        Dictionary of mocked metrics for verification
    """
    from contextlib import contextmanager

    metrics = {}

    # Mock Gauge metrics
    for metric_name in [
        "cli_pool_workers_total",
        "cli_pool_workers_available",
        "cli_pool_workers_busy",
        "cli_pool_queue_depth",
    ]:
        mock_gauge = Mock()
        mock_gauge.set = Mock()
        monkeypatch.setattr(f"src.cli_pool.manager.{metric_name}", mock_gauge)
        metrics[metric_name] = mock_gauge

    # Mock Counter metric
    mock_counter = Mock()
    mock_counter.inc = Mock()
    monkeypatch.setattr("src.cli_pool.manager.cli_pool_worker_restarts_total", mock_counter)
    metrics["cli_pool_worker_restarts_total"] = mock_counter

    # Mock record_cli_request context manager
    @contextmanager
    def mock_record(*args, **kwargs):
        yield

    monkeypatch.setattr("src.cli_pool.manager.record_cli_request", mock_record)

    return metrics


# ============================================================================
# Integration Test Fixtures (Data Formulator HTTP Client)
# ============================================================================


@pytest.fixture
def test_csv_files() -> dict[str, Path]:
    """Provide paths to test data files.

    Returns:
        Dictionary mapping file types to their paths
    """
    base_path = Path("tests/data")
    return {
        "small": base_path / "sales_small.csv",
        "medium": base_path / "sales_medium.csv",
        "large": base_path / "sales_large.csv",
        "json": base_path / "products.json",
    }


@pytest.fixture
async def integration_client(data_formulator_config: DataFormulatorConfig):
    """Provide real DataFormulatorClient for integration tests.

    This fixture:
    - Checks for ANTHROPIC_API_KEY environment variable
    - Auto-detects Claude Code vs Anthropic API environment
    - Verifies Data Formulator server is running
    - Skips tests if prerequisites are not met

    Args:
        data_formulator_config: Data Formulator configuration fixture

    Yields:
        Tuple of (DataFormulatorClient instance, environment type string)

    Skips:
        - If ANTHROPIC_API_KEY is not set
        - If Data Formulator server is not running on localhost:5000
    """
    import os

    import httpx

    from src.client.data_formulator import DataFormulatorClient

    # Check for API key
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        pytest.skip("ANTHROPIC_API_KEY environment variable not set")

    # Auto-detect environment type
    is_claude_code = api_key and all(c == '9' for c in api_key.replace('-', ''))
    env_type = "Claude Code" if is_claude_code else "Anthropic API"

    # Verify server is running
    try:
        response = httpx.get("http://localhost:5000/api/hello", timeout=5)
        response.raise_for_status()
    except Exception as e:
        pytest.skip(f"Data Formulator server not running on localhost:5000: {e}")

    # Create client with longer timeout for real transformations
    config = DataFormulatorConfig(
        base_url=data_formulator_config.base_url,
        timeout=60,  # 60 seconds for LLM operations
        max_connections=data_formulator_config.max_connections,
        retry_attempts=data_formulator_config.retry_attempts,
    )

    client = DataFormulatorClient(config)

    yield client, env_type

    # Cleanup: ensure client is shutdown if it was started
    if client.is_running:
        await client.shutdown()


@pytest.fixture
def server_health_check() -> bool:
    """Check if Data Formulator server is healthy.

    Returns:
        True if server is responding, False otherwise
    """
    import httpx

    try:
        response = httpx.get("http://localhost:5000/api/hello", timeout=5)
        response.raise_for_status()
        return True
    except Exception:
        return False
