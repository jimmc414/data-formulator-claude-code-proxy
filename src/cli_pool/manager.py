"""
CLI Pool Manager for Claude Code Data Formulator Proxy.

This module provides the CLIPoolManager class for managing a pool of Claude CLI
worker processes, including lifecycle management, request routing, health
monitoring, and automatic failure recovery.
"""

import asyncio
from contextlib import suppress
from typing import Any

from src.cli_pool.process import CLIProcess, ProcessStatus
from src.monitoring.metrics import (
    cli_pool_queue_depth,
    cli_pool_worker_restarts_total,
    cli_pool_workers_available,
    cli_pool_workers_busy,
    cli_pool_workers_total,
    record_cli_request,
)
from src.utils.config import CLIPoolConfig
from src.utils.errors import CLIProcessError
from src.utils.logging import get_logger

log = get_logger(__name__)


class CLIPoolManager:
    """
    Manages a pool of Claude CLI worker processes.

    This class provides:
    - Worker pool lifecycle management (start, shutdown)
    - Request routing and load balancing (round-robin)
    - Request queuing with backpressure
    - Health monitoring and automatic restart
    - Metrics and statistics

    Attributes:
        config: CLI pool configuration
        workers: List of CLIProcess instances
        request_queue: Async queue for pending requests
        current_worker_index: Index for round-robin load balancing
        health_check_task: Background health monitoring task
        is_running: Flag indicating if pool is active
    """

    def __init__(self, config: CLIPoolConfig) -> None:
        """
        Initialize the CLI pool manager.

        Args:
            config: CLI pool configuration containing pool size, timeouts, etc.
        """
        self.config = config
        self.workers: list[CLIProcess] = []
        self.request_queue: asyncio.Queue[tuple[str, asyncio.Future[str]]] = asyncio.Queue(
            maxsize=config.max_queue_size
        )
        self.current_worker_index = 0
        self.health_check_task: asyncio.Task[None] | None = None
        self.is_running = False

        log.info(
            "cli_pool_manager_initialized",
            pool_size=config.pool_size,
            max_queue_size=config.max_queue_size,
            timeout=config.timeout,
            model=config.model,
        )

    def get_available_workers(self) -> list[CLIProcess]:
        """
        Get list of workers that are ready to accept requests.

        Returns:
            List of CLIProcess instances in READY status
        """
        return [w for w in self.workers if w.status == ProcessStatus.READY]

    def get_pool_stats(self) -> dict[str, Any]:
        """
        Get statistics about the worker pool.

        Returns:
            Dictionary containing pool metrics and statistics
        """
        ready_count = sum(1 for w in self.workers if w.status == ProcessStatus.READY)
        busy_count = sum(1 for w in self.workers if w.status == ProcessStatus.BUSY)
        failed_count = sum(1 for w in self.workers if w.status == ProcessStatus.FAILED)

        total_requests = sum(w.total_requests for w in self.workers)
        total_failures = sum(w.total_failures for w in self.workers)

        return {
            "pool_size": len(self.workers),
            "workers_ready": ready_count,
            "workers_busy": busy_count,
            "workers_failed": failed_count,
            "queue_depth": self.request_queue.qsize(),
            "queue_capacity": self.config.max_queue_size,
            "total_requests": total_requests,
            "total_failures": total_failures,
            "success_rate": (
                (total_requests - total_failures) / total_requests if total_requests > 0 else 0.0
            ),
            "is_running": self.is_running,
        }

    async def start(self) -> None:
        """
        Start the worker pool.

        Spawns all worker processes and starts background health monitoring.

        Raises:
            CLIProcessError: If pool fails to start or workers fail to initialize
        """
        if self.is_running:
            log.warning("cli_pool_already_running")
            return

        log.info(
            "cli_pool_starting",
            pool_size=self.config.pool_size,
        )

        # Create and start all workers
        start_errors = []
        for i in range(self.config.pool_size):
            try:
                worker = CLIProcess(self.config)
                await worker.start()
                self.workers.append(worker)
                log.info(
                    "cli_pool_worker_started",
                    worker_index=i,
                    process_id=str(worker.process_id),
                )
            except Exception as e:
                start_errors.append((i, str(e)))
                log.exception(
                    "cli_pool_worker_start_failed",
                    worker_index=i,
                    error=str(e),
                )

        # Check if we have enough workers
        if len(self.workers) == 0:
            raise CLIProcessError(
                f"Failed to start any workers: {start_errors}",
                pool_size=self.config.pool_size,
                errors=start_errors,
            )

        if len(self.workers) < self.config.pool_size:
            log.warning(
                "cli_pool_partial_start",
                expected=self.config.pool_size,
                actual=len(self.workers),
                errors=start_errors,
            )

        # Start health monitoring
        self.health_check_task = asyncio.create_task(self._health_monitor())
        self.is_running = True

        # Update metrics
        cli_pool_workers_total.set(len(self.workers))
        available_count = len(self.get_available_workers())
        cli_pool_workers_available.set(available_count)
        cli_pool_workers_busy.set(0)
        cli_pool_queue_depth.set(0)

        log.info(
            "cli_pool_started",
            workers_count=len(self.workers),
            pool_size=self.config.pool_size,
        )

    async def shutdown(self) -> None:
        """
        Shutdown the worker pool.

        Gracefully terminates all workers and stops background tasks.
        """
        if not self.is_running:
            log.debug("cli_pool_already_stopped")
            return

        log.info("cli_pool_shutting_down", workers_count=len(self.workers))

        # Stop health monitoring
        if self.health_check_task is not None:
            self.health_check_task.cancel()
            with suppress(asyncio.CancelledError):
                await self.health_check_task
            self.health_check_task = None

        # Terminate all workers
        termination_tasks = []
        for worker in self.workers:
            termination_tasks.append(worker.terminate())

        # Wait for all workers to terminate
        await asyncio.gather(*termination_tasks, return_exceptions=True)

        # Clear worker list
        self.workers.clear()

        # Clear request queue
        while not self.request_queue.empty():
            try:
                _, future = self.request_queue.get_nowait()
                if not future.done():
                    future.set_exception(CLIProcessError("Pool shutdown during request processing"))
            except asyncio.QueueEmpty:
                break

        self.is_running = False

        log.info("cli_pool_shutdown_complete")

    async def execute_request(self, prompt: str) -> str:
        """
        Execute a request using an available worker.

        Routes the request to an available worker using round-robin load
        balancing. If all workers are busy, queues the request.

        Args:
            prompt: The user prompt to send to Claude

        Returns:
            The response from Claude

        Raises:
            CLIProcessError: If no workers are available or request fails
        """
        if not self.is_running:
            raise CLIProcessError("Pool is not running")

        log.debug("cli_pool_execute_request", prompt_length=len(prompt))

        # Get available workers
        available_workers = self.get_available_workers()

        if not available_workers:
            # All workers busy - try to queue request
            if self.request_queue.full():
                raise CLIProcessError(
                    "Request queue is full - backpressure applied",
                    queue_size=self.request_queue.qsize(),
                    max_queue_size=self.config.max_queue_size,
                )

            # Queue the request
            log.info(
                "cli_pool_queuing_request",
                queue_depth=self.request_queue.qsize(),
                prompt_length=len(prompt),
            )

            # Create future for the response
            response_future: asyncio.Future[str] = asyncio.Future()
            await self.request_queue.put((prompt, response_future))

            # Wait for the response
            return await response_future

        # Round-robin selection
        worker = available_workers[self.current_worker_index % len(available_workers)]
        self.current_worker_index = (self.current_worker_index + 1) % len(self.workers)

        log.debug(
            "cli_pool_routing_request",
            worker_id=str(worker.process_id),
            worker_index=self.current_worker_index,
        )

        # Execute request with metrics tracking
        try:
            response = await worker.execute(prompt)

            # Record successful request
            with record_cli_request(success=True):
                pass

            log.debug(
                "cli_pool_request_completed",
                worker_id=str(worker.process_id),
                response_length=len(response),
            )

            # Update pool metrics
            cli_pool_queue_depth.set(self.request_queue.qsize())
            cli_pool_workers_available.set(len(self.get_available_workers()))
            cli_pool_workers_busy.set(
                sum(1 for w in self.workers if w.status == ProcessStatus.BUSY)
            )

            return response

        except Exception as e:
            # Record failed request
            with record_cli_request(success=False):
                pass

            log.exception(
                "cli_pool_request_failed",
                worker_id=str(worker.process_id),
                error=str(e),
            )
            raise

    async def _health_monitor(self) -> None:
        """
        Background task for health monitoring.

        Periodically checks worker health and restarts failed workers.
        """
        log.info(
            "cli_pool_health_monitor_started",
            check_interval=self.config.health_check_interval,
        )

        try:
            while self.is_running:
                # Wait for next health check interval
                await asyncio.sleep(self.config.health_check_interval)

                log.debug("cli_pool_health_check_running", workers=len(self.workers))

                # Check health of all workers
                failed_workers = []
                for worker in self.workers:
                    is_healthy = await worker.health_check()

                    if not is_healthy:
                        log.warning(
                            "cli_pool_worker_unhealthy",
                            worker_id=str(worker.process_id),
                            status=worker.status.value,
                        )
                        failed_workers.append(worker)

                # Restart failed workers
                for worker in failed_workers:
                    await self._restart_worker(worker)

                # Log health status and update metrics
                stats = self.get_pool_stats()
                log.info(
                    "cli_pool_health_check_complete",
                    workers_ready=stats["workers_ready"],
                    workers_busy=stats["workers_busy"],
                    workers_failed=stats["workers_failed"],
                )

                # Update pool metrics
                cli_pool_workers_total.set(len(self.workers))
                cli_pool_workers_available.set(stats["workers_ready"])
                cli_pool_workers_busy.set(stats["workers_busy"])
                cli_pool_queue_depth.set(stats["queue_depth"])

        except asyncio.CancelledError:
            log.info("cli_pool_health_monitor_cancelled")
            raise
        except Exception as e:
            log.exception(
                "cli_pool_health_monitor_error",
                error=str(e),
            )

    async def _restart_worker(self, worker: CLIProcess) -> None:
        """
        Restart a failed worker.

        Terminates the failed worker and spawns a replacement.

        Args:
            worker: The failed CLIProcess to restart
        """
        log.warning(
            "cli_pool_restarting_worker",
            worker_id=str(worker.process_id),
            total_requests=worker.total_requests,
            total_failures=worker.total_failures,
        )

        try:
            # Terminate the failed worker
            await worker.terminate(force=True)

            # Find worker index in pool
            try:
                worker_index = self.workers.index(worker)
            except ValueError:
                log.exception(
                    "cli_pool_worker_not_in_pool",
                    worker_id=str(worker.process_id),
                )
                return

            # Create and start replacement worker
            try:
                new_worker = CLIProcess(self.config)
                await new_worker.start()

                # Replace in pool
                self.workers[worker_index] = new_worker

                # Increment restart counter with reason label
                cli_pool_worker_restarts_total.labels(reason="health_check_failure").inc()

                log.info(
                    "cli_pool_worker_restarted",
                    old_worker_id=str(worker.process_id),
                    new_worker_id=str(new_worker.process_id),
                    worker_index=worker_index,
                )

            except Exception as e:
                log.exception(
                    "cli_pool_restart_failed",
                    worker_id=str(worker.process_id),
                    error=str(e),
                )
                # Keep the failed worker in pool for now
                # It will be retried on next health check

        except Exception as e:
            log.exception(
                "cli_pool_worker_termination_failed",
                worker_id=str(worker.process_id),
                error=str(e),
            )
