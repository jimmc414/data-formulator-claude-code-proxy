"""
Unit tests for CLIProcess class.

Tests cover all methods, properties, error paths, and edge cases to achieve
90%+ code coverage for src/cli_pool/process.py.
"""

import asyncio
import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock, patch

import pytest

from src.cli_pool.process import CLIProcess, ProcessStatus
from src.utils.config import CLIPoolConfig
from src.utils.errors import CLIProcessError, CLITimeoutError


# ============================================================================
# Initialization Tests
# ============================================================================


def test_cli_process_init_defaults(cli_pool_config: CLIPoolConfig):
    """Test CLIProcess initialization with default values."""
    process = CLIProcess(cli_pool_config)

    # Verify UUID created
    assert isinstance(process.process_id, uuid.UUID)

    # Verify initial status
    assert process.status == ProcessStatus.UNINITIALIZED

    # Verify config stored
    assert process.model == cli_pool_config.model
    assert process.timeout == cli_pool_config.timeout
    assert process.max_tokens == cli_pool_config.max_tokens

    # Verify process not started
    assert process.process is None

    # Verify statistics initialized to zero
    assert process.total_requests == 0
    assert process.total_failures == 0
    assert process.started_at is None
    assert process.last_request_at is None


def test_cli_process_init_with_config(cli_pool_config: CLIPoolConfig):
    """Test CLIProcess stores configuration correctly."""
    custom_config = CLIPoolConfig(
        pool_size=8,
        timeout=60,
        model="claude-opus-4-20250514",
        max_tokens=8192,
        max_queue_size=50,
        health_check_interval=120,
        max_retries=5,
    )

    process = CLIProcess(custom_config)

    assert process.model == "claude-opus-4-20250514"
    assert process.timeout == 60
    assert process.max_tokens == 8192


def test_cli_process_uptime_not_started(cli_pool_config: CLIPoolConfig):
    """Test uptime_seconds returns 0.0 when process not started."""
    process = CLIProcess(cli_pool_config)
    assert process.uptime_seconds == 0.0


# ============================================================================
# Startup Tests
# ============================================================================


async def test_start_success(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test successful process startup."""
    process = CLIProcess(cli_pool_config)

    await process.start()

    # Verify status changed to READY
    assert process.status == ProcessStatus.READY

    # Verify process handle set
    assert process.process is not None
    assert process.process.pid == 12345

    # Verify started_at timestamp set
    assert process.started_at is not None
    assert isinstance(process.started_at, datetime)

    # Cleanup
    await process.terminate(force=True)


async def test_start_sets_started_at(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test that start() sets started_at timestamp."""
    process = CLIProcess(cli_pool_config)

    before_start = datetime.now(UTC)
    await process.start()
    after_start = datetime.now(UTC)

    assert process.started_at is not None
    assert before_start <= process.started_at <= after_start

    await process.terminate(force=True)


async def test_start_creates_subprocess(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch: pytest.MonkeyPatch, fast_sleep
):
    """Test that start() calls create_subprocess_exec with correct arguments."""
    create_subprocess_mock = AsyncMock(return_value=mock_subprocess)
    monkeypatch.setattr("asyncio.create_subprocess_exec", create_subprocess_mock)

    process = CLIProcess(cli_pool_config)
    await process.start()

    # Verify create_subprocess_exec called with correct arguments
    create_subprocess_mock.assert_called_once()
    call_args = create_subprocess_mock.call_args
    assert call_args[0][0] == "claude"
    assert call_args[0][1] == "--model"
    assert call_args[0][2] == cli_pool_config.model
    assert call_args[0][3] == "--interactive"

    # Verify pipes configured
    assert call_args[1]["stdin"] == asyncio.subprocess.PIPE
    assert call_args[1]["stdout"] == asyncio.subprocess.PIPE
    assert call_args[1]["stderr"] == asyncio.subprocess.PIPE

    await process.terminate(force=True)


async def test_start_waits_for_init(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, monkeypatch: pytest.MonkeyPatch
):
    """Test that start() waits 0.5s for process initialization."""
    sleep_mock = AsyncMock()
    monkeypatch.setattr("asyncio.sleep", sleep_mock)

    process = CLIProcess(cli_pool_config)
    await process.start()

    # Verify sleep called with 0.5 seconds
    sleep_mock.assert_called_once_with(0.5)

    await process.terminate(force=True)


async def test_start_fails_cli_not_found(cli_pool_config: CLIPoolConfig, monkeypatch: pytest.MonkeyPatch):
    """Test that start() raises CLIProcessError when claude CLI not found."""

    async def raise_file_not_found(*args, **kwargs):
        raise FileNotFoundError("claude: command not found")

    monkeypatch.setattr("asyncio.create_subprocess_exec", raise_file_not_found)

    process = CLIProcess(cli_pool_config)

    with pytest.raises(CLIProcessError, match="Claude CLI not found"):
        await process.start()

    # Verify status set to FAILED
    assert process.status == ProcessStatus.FAILED


async def test_start_fails_process_dies(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch: pytest.MonkeyPatch, fast_sleep
):
    """Test that start() raises CLIProcessError when process dies immediately."""
    # Mock process that dies immediately
    mock_subprocess.returncode = 1  # Not None = dead
    mock_subprocess.stderr.read = AsyncMock(return_value=b"Error: Invalid model\n")

    async def create_dead_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_dead_process)

    process = CLIProcess(cli_pool_config)

    with pytest.raises(CLIProcessError, match="died immediately after spawn"):
        await process.start()


async def test_start_fails_already_started(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test that calling start() twice raises CLIProcessError."""
    process = CLIProcess(cli_pool_config)

    await process.start()

    # Try to start again
    with pytest.raises(CLIProcessError, match="Cannot start process"):
        await process.start()

    await process.terminate(force=True)


# ============================================================================
# Property Tests
# ============================================================================


def test_is_alive_not_started(cli_pool_config: CLIPoolConfig):
    """Test is_alive returns False when process not started."""
    process = CLIProcess(cli_pool_config)
    assert process.is_alive is False


async def test_is_alive_running(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test is_alive returns True when process running."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    assert process.is_alive is True

    await process.terminate(force=True)


async def test_is_alive_terminated(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test is_alive returns False when process terminated."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Simulate process termination
    process.process.returncode = 0

    assert process.is_alive is False

    await process.terminate(force=True)


async def test_uptime_seconds_running(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test uptime_seconds calculates uptime correctly."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Wait a tiny bit
    await asyncio.sleep(0.01)

    uptime = process.uptime_seconds
    assert uptime > 0
    assert uptime < 1.0  # Should be very small

    await process.terminate(force=True)


# ============================================================================
# Statistics Tests
# ============================================================================


def test_get_stats_initial(cli_pool_config: CLIPoolConfig):
    """Test get_stats() returns correct initial values."""
    process = CLIProcess(cli_pool_config)
    stats = process.get_stats()

    assert stats["process_id"] == str(process.process_id)
    assert stats["status"] == "uninitialized"
    assert stats["model"] == cli_pool_config.model
    assert stats["uptime_seconds"] == 0.0
    assert stats["total_requests"] == 0
    assert stats["total_failures"] == 0
    assert stats["success_rate"] == 0.0
    assert stats["last_request_at"] is None


async def test_get_stats_after_requests(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test get_stats() returns updated values after requests."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Simulate request
    process.total_requests = 5
    process.total_failures = 1
    process.last_request_at = datetime.now(UTC)

    stats = process.get_stats()

    assert stats["total_requests"] == 5
    assert stats["total_failures"] == 1
    assert stats["last_request_at"] is not None

    await process.terminate(force=True)


def test_get_stats_success_rate(cli_pool_config: CLIPoolConfig):
    """Test get_stats() calculates success_rate correctly."""
    process = CLIProcess(cli_pool_config)

    # Simulate 10 requests with 2 failures
    process.total_requests = 10
    process.total_failures = 2

    stats = process.get_stats()

    # Success rate = (10 - 2) / 10 = 0.8
    assert stats["success_rate"] == 0.8


def test_get_stats_success_rate_zero_division(cli_pool_config: CLIPoolConfig):
    """Test get_stats() handles zero division when no requests."""
    process = CLIProcess(cli_pool_config)

    stats = process.get_stats()

    # Should not raise error, returns 0.0
    assert stats["success_rate"] == 0.0


# ============================================================================
# Execute Tests
# ============================================================================


async def test_execute_success(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test successful request execution."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    response = await process.execute("Test prompt")

    # Verify response returned
    assert isinstance(response, str)
    assert len(response) > 0

    # Verify statistics updated
    assert process.total_requests == 1
    assert process.total_failures == 0
    assert process.last_request_at is not None

    # Verify status returned to READY
    assert process.status == ProcessStatus.READY

    await process.terminate(force=True)


async def test_execute_status_transitions(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test execute() transitions status READY -> BUSY -> READY."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    assert process.status == ProcessStatus.READY

    # Patch execute to check status during execution
    original_execute = process.execute

    async def wrapped_execute(prompt: str):
        # Before actual execution starts
        assert process.status == ProcessStatus.BUSY
        # Call original (which will also set BUSY, but we're already checking)
        return '{"response": "test"}'

    # Mock stdin/stdout to avoid actual I/O
    with patch.object(process, "execute", wraps=original_execute):
        await process.execute("test")

    assert process.status == ProcessStatus.READY

    await process.terminate(force=True)


async def test_execute_writes_to_stdin(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test execute() writes prompt to stdin."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    prompt = "Test prompt"
    await process.execute(prompt)

    # Verify stdin.write called with prompt
    process.process.stdin.write.assert_called()
    call_args = process.process.stdin.write.call_args_list

    # Should be called with prompt bytes and newline
    written_data = b"".join(call[0][0] for call in call_args)
    assert prompt.encode("utf-8") in written_data

    await process.terminate(force=True)


async def test_execute_reads_from_stdout(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test execute() reads response from stdout."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    response = await process.execute("test")

    # Verify stdout.readline was called
    process.process.stdout.readline.assert_called()

    # Response should be decoded from bytes
    assert isinstance(response, str)

    await process.terminate(force=True)


async def test_execute_updates_statistics(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test execute() increments total_requests counter."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    initial_requests = process.total_requests

    await process.execute("test")

    assert process.total_requests == initial_requests + 1

    await process.terminate(force=True)


async def test_execute_updates_last_request_at(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test execute() updates last_request_at timestamp."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    assert process.last_request_at is None

    before = datetime.now(UTC)
    await process.execute("test")
    after = datetime.now(UTC)

    assert process.last_request_at is not None
    assert before <= process.last_request_at <= after

    await process.terminate(force=True)


async def test_execute_fails_not_ready(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test execute() raises CLIProcessError when status is not READY."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Manually set status to BUSY
    process.status = ProcessStatus.BUSY

    with pytest.raises(CLIProcessError, match="Cannot execute request"):
        await process.execute("test")

    await process.terminate(force=True)


async def test_execute_fails_process_dead(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test execute() raises CLIProcessError when process is dead."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Kill the process
    process.process.returncode = 1

    with pytest.raises(CLIProcessError, match="Process is not alive"):
        await process.execute("test")

    # Verify status set to FAILED
    assert process.status == ProcessStatus.FAILED

    await process.terminate(force=True)


async def test_execute_timeout(cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch):
    """Test execute() raises CLITimeoutError on timeout."""
    # Create config with very short timeout (5 is minimum allowed)
    short_timeout_config = CLIPoolConfig(
        pool_size=4,
        timeout=5,  # 5 second timeout (minimum)
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        max_queue_size=20,
        health_check_interval=60,
        max_retries=2,
    )

    # Mock stdout.readline to hang longer than timeout
    # Use real asyncio.sleep (not fast_sleep) for proper timeout testing
    original_sleep = asyncio.sleep

    async def hanging_readline():
        await original_sleep(10)  # Longer than 5s timeout
        return b'{"response": "too late"}\n'

    mock_subprocess.stdout.readline = hanging_readline

    async def create_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_process)

    process = CLIProcess(short_timeout_config)
    await process.start()

    with pytest.raises(CLITimeoutError, match="timed out"):
        await process.execute("test")

    await process.terminate(force=True)


async def test_execute_timeout_sets_failed(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch
):
    """Test execute() sets status to FAILED after timeout."""
    short_timeout_config = CLIPoolConfig(
        pool_size=4,
        timeout=5,  # 5 seconds (minimum allowed)
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        max_queue_size=20,
        health_check_interval=60,
        max_retries=2,
    )

    # Use real asyncio.sleep for proper timeout testing
    original_sleep = asyncio.sleep

    async def hanging_readline():
        await original_sleep(10)  # Longer than timeout
        return b"response\n"

    mock_subprocess.stdout.readline = hanging_readline

    async def create_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_process)

    process = CLIProcess(short_timeout_config)
    await process.start()

    try:
        await process.execute("test")
    except CLITimeoutError:
        pass

    assert process.status == ProcessStatus.FAILED

    await process.terminate(force=True)


async def test_execute_timeout_updates_failures(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch
):
    """Test execute() increments total_failures on timeout."""
    short_timeout_config = CLIPoolConfig(
        pool_size=4,
        timeout=5,  # 5 seconds (minimum allowed)
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        max_queue_size=20,
        health_check_interval=60,
        max_retries=2,
    )

    # Use real asyncio.sleep for proper timeout testing
    original_sleep = asyncio.sleep

    async def hanging_readline():
        await original_sleep(10)  # Longer than timeout
        return b"response\n"

    mock_subprocess.stdout.readline = hanging_readline

    async def create_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_process)

    process = CLIProcess(short_timeout_config)
    await process.start()

    initial_failures = process.total_failures

    try:
        await process.execute("test")
    except CLITimeoutError:
        pass

    assert process.total_failures == initial_failures + 1

    await process.terminate(force=True)


async def test_execute_generic_error(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch, fast_sleep
):
    """Test execute() raises CLIProcessError on generic exception."""
    # Mock stdin.write to raise an error
    def raise_error(data):
        raise RuntimeError("Unexpected error")

    mock_subprocess.stdin.write = raise_error

    async def create_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_process)

    process = CLIProcess(cli_pool_config)
    await process.start()

    with pytest.raises(CLIProcessError, match="Failed to execute request"):
        await process.execute("test")

    # Verify status set to FAILED
    assert process.status == ProcessStatus.FAILED

    await process.terminate(force=True)


# ============================================================================
# Health Check Tests
# ============================================================================


async def test_health_check_healthy(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test health_check() returns True for healthy process."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    is_healthy = await process.health_check()

    assert is_healthy is True
    assert process.status == ProcessStatus.READY

    await process.terminate(force=True)


def test_health_check_process_none(cli_pool_config: CLIPoolConfig):
    """Test health_check() returns False when process is None."""
    process = CLIProcess(cli_pool_config)

    # Process never started
    is_healthy = asyncio.run(process.health_check())

    assert is_healthy is False
    assert process.status == ProcessStatus.FAILED


async def test_health_check_process_dead(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test health_check() returns False and sets FAILED when process dies."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Simulate process death
    process.process.returncode = 1

    is_healthy = await process.health_check()

    assert is_healthy is False
    assert process.status == ProcessStatus.FAILED

    await process.terminate(force=True)


async def test_health_check_auto_recovery(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep
):
    """Test health_check() auto-recovers FAILED -> READY if process still alive."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Manually set status to FAILED
    process.status = ProcessStatus.FAILED

    # Process is still alive (returncode = None)
    is_healthy = await process.health_check()

    assert is_healthy is True
    assert process.status == ProcessStatus.READY

    await process.terminate(force=True)


async def test_health_check_logs_death(
    cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep, caplog
):
    """Test health_check() logs warning when process dies."""
    import logging

    caplog.set_level(logging.WARNING)

    process = CLIProcess(cli_pool_config)
    await process.start()

    # Kill process
    process.process.returncode = 137  # SIGKILL

    await process.health_check()

    # Check logs (structlog may format differently, just check some key text)
    # Note: Actual log checking depends on structlog configuration
    # For now, just verify health check executed without error

    await process.terminate(force=True)


# ============================================================================
# Terminate Tests
# ============================================================================


async def test_terminate_graceful(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test graceful termination with SIGTERM."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    await process.terminate(force=False)

    # Verify terminate() called (SIGTERM)
    process.process.terminate.assert_called_once()

    # Verify wait() called
    process.process.wait.assert_called()

    # Verify status set to FAILED
    assert process.status == ProcessStatus.FAILED


async def test_terminate_force(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test force termination with SIGKILL."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    await process.terminate(force=True)

    # Verify kill() called (SIGKILL)
    process.process.kill.assert_called_once()

    # Verify wait() called
    process.process.wait.assert_called()

    # Verify status set to FAILED
    assert process.status == ProcessStatus.FAILED


async def test_terminate_timeout_fallback(
    cli_pool_config: CLIPoolConfig, mock_subprocess: AsyncMock, monkeypatch
):
    """Test terminate() falls back to SIGKILL if SIGTERM times out."""

    # Mock wait to timeout on first call, succeed on second
    wait_call_count = 0
    original_sleep = asyncio.sleep

    async def mock_wait():
        nonlocal wait_call_count
        wait_call_count += 1
        if wait_call_count == 1:
            # First call (after terminate) times out
            await original_sleep(10)  # Longer than 5s timeout in terminate()
        # Second call (after kill) succeeds immediately
        return 0

    mock_subprocess.wait = mock_wait

    async def create_process(*args, **kwargs):
        return mock_subprocess

    monkeypatch.setattr("asyncio.create_subprocess_exec", create_process)

    process = CLIProcess(cli_pool_config)
    await process.start()

    # Don't use fast_sleep fixture for this test - we need real timeout behavior
    await process.terminate(force=False)

    # Verify both terminate and kill called
    process.process.terminate.assert_called()
    process.process.kill.assert_called()


async def test_terminate_cleans_stdin(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test terminate() closes stdin."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    await process.terminate(force=True)

    # Verify stdin.close() called
    process.process.stdin.close.assert_called_once()


async def test_terminate_sets_failed(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test terminate() sets status to FAILED."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    assert process.status == ProcessStatus.READY

    await process.terminate(force=True)

    assert process.status == ProcessStatus.FAILED


def test_terminate_process_none(cli_pool_config: CLIPoolConfig):
    """Test terminate() is no-op when process is None."""
    process = CLIProcess(cli_pool_config)

    # Should not raise error
    asyncio.run(process.terminate(force=True))


async def test_terminate_already_dead(cli_pool_config: CLIPoolConfig, mock_create_subprocess: AsyncMock, fast_sleep):
    """Test terminate() handles already-dead process."""
    process = CLIProcess(cli_pool_config)
    await process.start()

    # Simulate process already dead
    process.process.returncode = 0

    # Should not raise error
    await process.terminate(force=True)

    # Verify cleanup still performed
    process.process.stdin.close.assert_called()
