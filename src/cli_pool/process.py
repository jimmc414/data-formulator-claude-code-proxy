"""
CLI Process management for Claude Code Data Formulator Proxy.

This module provides the CLIProcess class for managing individual Claude CLI
subprocess instances, including lifecycle management, health monitoring, and
request execution.
"""

import asyncio
import uuid
from datetime import UTC, datetime
from enum import Enum
from typing import Any

from src.utils.config import CLIPoolConfig
from src.utils.errors import CLIProcessError, CLITimeoutError
from src.utils.logging import get_logger

log = get_logger(__name__)


class ProcessStatus(Enum):
    """Status of a CLI process."""

    UNINITIALIZED = "uninitialized"  # Process not yet started
    READY = "ready"  # Process ready to accept requests
    BUSY = "busy"  # Process currently handling a request
    FAILED = "failed"  # Process has failed and needs restart


class CLIProcess:
    """
    Manages a single Claude CLI subprocess.

    This class handles the lifecycle of a Claude CLI process, including:
    - Spawning and initializing the subprocess
    - Executing requests via stdin/stdout
    - Health monitoring and failure detection
    - Graceful shutdown and cleanup

    Attributes:
        process_id: Unique identifier for this process
        status: Current status of the process
        model: Claude model name (e.g., "claude-sonnet-4-20250514")
        timeout: Request timeout in seconds
        max_tokens: Maximum tokens for responses
        process: Subprocess handle (None until started)
        total_requests: Total number of requests handled
        total_failures: Total number of failed requests
        started_at: Timestamp when process was started
        last_request_at: Timestamp of last request
    """

    def __init__(self, config: CLIPoolConfig) -> None:
        """
        Initialize a CLI process.

        Args:
            config: CLI pool configuration containing model, timeout, and token settings
        """
        self.process_id = uuid.uuid4()
        self.status = ProcessStatus.UNINITIALIZED
        self.model = config.model
        self.timeout = config.timeout
        self.max_tokens = config.max_tokens

        # Subprocess handle (set during start())
        self.process: asyncio.subprocess.Process | None = None

        # Statistics
        self.total_requests = 0
        self.total_failures = 0
        self.started_at: datetime | None = None
        self.last_request_at: datetime | None = None

        log.info(
            "cli_process_initialized",
            process_id=str(self.process_id),
            model=self.model,
            timeout=self.timeout,
            max_tokens=self.max_tokens,
        )

    @property
    def uptime_seconds(self) -> float:
        """
        Calculate process uptime in seconds.

        Returns:
            Uptime in seconds, or 0.0 if process not started
        """
        if self.started_at is None:
            return 0.0
        return (datetime.now(UTC) - self.started_at).total_seconds()

    @property
    def is_alive(self) -> bool:
        """
        Check if the subprocess is alive.

        Returns:
            True if process is running, False otherwise
        """
        if self.process is None:
            return False
        return self.process.returncode is None

    def get_stats(self) -> dict[str, Any]:
        """
        Get process statistics.

        Returns:
            Dictionary containing process metrics and statistics
        """
        return {
            "process_id": str(self.process_id),
            "status": self.status.value,
            "model": self.model,
            "uptime_seconds": self.uptime_seconds,
            "total_requests": self.total_requests,
            "total_failures": self.total_failures,
            "success_rate": (
                (self.total_requests - self.total_failures) / self.total_requests
                if self.total_requests > 0
                else 0.0
            ),
            "last_request_at": (self.last_request_at.isoformat() if self.last_request_at else None),
        }

    async def start(self) -> None:
        """
        Start the CLI subprocess.

        Spawns the Claude CLI process with the configured model and waits for
        it to be ready to accept requests.

        Raises:
            CLIProcessError: If process fails to start or initial health check fails
        """
        if self.status != ProcessStatus.UNINITIALIZED:
            raise CLIProcessError(
                f"Cannot start process in {self.status.value} state",
                process_id=str(self.process_id),
                current_status=self.status.value,
            )

        log.info(
            "cli_process_starting",
            process_id=str(self.process_id),
            model=self.model,
        )

        try:
            # Spawn Claude CLI subprocess with interactive mode
            self.process = await asyncio.create_subprocess_exec(
                "claude",
                "--model",
                self.model,
                "--interactive",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            # Record start time
            self.started_at = datetime.now(UTC)

            log.info(
                "cli_process_spawned",
                process_id=str(self.process_id),
                pid=self.process.pid,
            )

            # Wait briefly for process to initialize
            await asyncio.sleep(0.5)

            # Verify process is still alive
            if not self.is_alive:
                stderr_output = ""
                if self.process.stderr:
                    stderr_bytes = await self.process.stderr.read()
                    stderr_output = stderr_bytes.decode("utf-8", errors="replace")

                raise CLIProcessError(
                    "CLI process died immediately after spawn",
                    process_id=str(self.process_id),
                    stderr=stderr_output,
                )

            # Mark as ready
            self.status = ProcessStatus.READY

            log.info(
                "cli_process_ready",
                process_id=str(self.process_id),
                pid=self.process.pid,
                uptime=self.uptime_seconds,
            )

        except FileNotFoundError as e:
            self.status = ProcessStatus.FAILED
            raise CLIProcessError(
                "Claude CLI not found - ensure 'claude' command is in PATH",
                process_id=str(self.process_id),
            ) from e

        except Exception as e:
            self.status = ProcessStatus.FAILED
            log.exception(
                "cli_process_start_failed",
                process_id=str(self.process_id),
                error=str(e),
            )
            raise CLIProcessError(
                f"Failed to start CLI process: {e}",
                process_id=str(self.process_id),
            ) from e

    async def execute(self, prompt: str) -> str:
        """
        Execute a request on this CLI process.

        Sends the prompt to the CLI process via stdin and reads the response
        from stdout. Handles timeouts and errors appropriately.

        Args:
            prompt: The user prompt to send to Claude

        Returns:
            The response from Claude

        Raises:
            CLIProcessError: If the process is not ready or has failed
            CLITimeoutError: If the request exceeds the timeout
        """
        # Verify process is ready
        if self.status != ProcessStatus.READY:
            raise CLIProcessError(
                f"Cannot execute request - process is {self.status.value}",
                process_id=str(self.process_id),
                current_status=self.status.value,
            )

        if self.process is None or not self.is_alive:
            self.status = ProcessStatus.FAILED
            raise CLIProcessError(
                "Process is not alive",
                process_id=str(self.process_id),
            )

        # Mark as busy
        self.status = ProcessStatus.BUSY
        start_time = datetime.now(UTC)

        log.info(
            "cli_process_executing",
            process_id=str(self.process_id),
            prompt_length=len(prompt),
        )

        try:
            # Send prompt to stdin with delimiter
            # Protocol: send prompt, expect response until EOF marker
            assert self.process.stdin is not None
            assert self.process.stdout is not None

            # Write prompt to stdin
            self.process.stdin.write(prompt.encode("utf-8"))
            self.process.stdin.write(b"\n")
            await self.process.stdin.drain()

            # Read response with timeout
            response_bytes = bytearray()
            async with asyncio.timeout(self.timeout):
                # Read until we get a response (simple implementation)
                # In practice, we might need a more sophisticated protocol
                while True:
                    line = await self.process.stdout.readline()
                    if not line:  # EOF
                        break
                    response_bytes.extend(line)
                    # Simple heuristic: stop after we get substantial output
                    # This is a placeholder - real implementation needs proper protocol
                    if len(response_bytes) > 100 and line.endswith(b"\n"):
                        break

            response = response_bytes.decode("utf-8", errors="replace").strip()

            # Update statistics
            self.total_requests += 1
            self.last_request_at = datetime.now(UTC)
            duration = (datetime.now(UTC) - start_time).total_seconds()

            log.info(
                "cli_process_executed",
                process_id=str(self.process_id),
                duration=duration,
                response_length=len(response),
            )

            # Mark as ready again
            self.status = ProcessStatus.READY
            return response

        except asyncio.TimeoutError as e:
            self.total_failures += 1
            self.status = ProcessStatus.FAILED
            log.exception(
                "cli_process_timeout",
                process_id=str(self.process_id),
                timeout=self.timeout,
            )
            raise CLITimeoutError(
                f"Request timed out after {self.timeout}s",
                process_id=str(self.process_id),
                timeout=self.timeout,
            ) from e

        except Exception as e:
            self.total_failures += 1
            self.status = ProcessStatus.FAILED
            log.exception(
                "cli_process_execution_failed",
                process_id=str(self.process_id),
                error=str(e),
            )
            raise CLIProcessError(
                f"Failed to execute request: {e}",
                process_id=str(self.process_id),
            ) from e

    async def health_check(self) -> bool:
        """
        Perform a health check on the CLI process.

        Checks if the process is still alive and responsive. Updates the
        process status based on the health check result.

        Returns:
            True if process is healthy, False otherwise
        """
        log.debug(
            "cli_process_health_check",
            process_id=str(self.process_id),
            current_status=self.status.value,
        )

        # If process was never started, it's not healthy
        if self.process is None:
            self.status = ProcessStatus.FAILED
            return False

        # Check if process is still alive
        if not self.is_alive:
            log.warning(
                "cli_process_died",
                process_id=str(self.process_id),
                exit_code=self.process.returncode,
            )
            self.status = ProcessStatus.FAILED
            return False

        # Process is alive
        # If it was marked as FAILED but is still running, mark as READY
        if self.status == ProcessStatus.FAILED:
            log.info(
                "cli_process_recovered",
                process_id=str(self.process_id),
            )
            self.status = ProcessStatus.READY

        return True

    async def terminate(self, force: bool = False) -> None:
        """
        Terminate the CLI process.

        Attempts graceful shutdown (SIGTERM) first, then falls back to
        force termination (SIGKILL) if needed.

        Args:
            force: If True, immediately use SIGKILL instead of SIGTERM
        """
        if self.process is None:
            log.debug(
                "cli_process_terminate_noop",
                process_id=str(self.process_id),
                reason="process_never_started",
            )
            return

        log.info(
            "cli_process_terminating",
            process_id=str(self.process_id),
            pid=self.process.pid,
            force=force,
        )

        try:
            if force:
                # Force termination with SIGKILL
                self.process.kill()
                log.info(
                    "cli_process_killed",
                    process_id=str(self.process_id),
                    pid=self.process.pid,
                )
            else:
                # Graceful termination with SIGTERM
                self.process.terminate()

                try:
                    # Wait for process to exit (5 second timeout)
                    await asyncio.wait_for(self.process.wait(), timeout=5.0)
                    log.info(
                        "cli_process_terminated_gracefully",
                        process_id=str(self.process_id),
                        pid=self.process.pid,
                    )
                except asyncio.TimeoutError:
                    # Process didn't exit, force kill it
                    log.warning(
                        "cli_process_terminate_timeout",
                        process_id=str(self.process_id),
                        pid=self.process.pid,
                    )
                    self.process.kill()
                    log.info(
                        "cli_process_killed_after_timeout",
                        process_id=str(self.process_id),
                        pid=self.process.pid,
                    )

            # Wait for process to fully exit
            await self.process.wait()

            # Clean up resources
            if self.process.stdin and not self.process.stdin.is_closing():
                self.process.stdin.close()
            if self.process.stdout and not self.process.stdout.at_eof():
                self.process.stdout.feed_eof()
            if self.process.stderr and not self.process.stderr.at_eof():
                self.process.stderr.feed_eof()

            self.status = ProcessStatus.FAILED

            log.info(
                "cli_process_terminated",
                process_id=str(self.process_id),
                uptime=self.uptime_seconds,
                total_requests=self.total_requests,
            )

        except Exception as e:
            log.exception(
                "cli_process_terminate_error",
                process_id=str(self.process_id),
                error=str(e),
            )
