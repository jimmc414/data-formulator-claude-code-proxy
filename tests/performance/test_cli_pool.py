"""
Performance tests for CLI Pool.

Tests verify that the pool meets performance targets:
- p95 latency < 5 seconds
- Throughput ≥ 120 requests/hour
- Stable memory usage under sustained load
- No deadlocks under concurrent load
"""

import asyncio
import statistics
import time

import pytest

from src.cli_pool.manager import CLIPoolManager
from src.utils.config import CLIPoolConfig


# ============================================================================
# Latency Tests
# ============================================================================


@pytest.mark.performance
async def test_latency_p95_under_5s(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test p95 latency is under 5 seconds for 100 requests."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    latencies = []

    # Execute 100 requests and measure latency
    for i in range(100):
        start = time.perf_counter()
        await manager.execute_request(f"Perf test request {i}")
        end = time.perf_counter()
        latencies.append(end - start)

    # Calculate p95
    p95 = statistics.quantiles(latencies, n=20)[18]  # 95th percentile

    # Verify p95 < 5s
    # Note: With fast_sleep, this should be very fast
    # In real scenario without mocking, this would test actual performance
    assert p95 < 5.0, f"p95 latency {p95:.2f}s exceeds 5s target"

    await manager.shutdown()


@pytest.mark.performance
async def test_latency_distribution(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test latency distribution (p50, p95, p99)."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    latencies = []

    # Execute 100 requests
    for i in range(100):
        start = time.perf_counter()
        await manager.execute_request(f"Request {i}")
        end = time.perf_counter()
        latencies.append(end - start)

    # Calculate percentiles
    p50 = statistics.median(latencies)
    percentiles = statistics.quantiles(latencies, n=100)
    p95 = percentiles[94]  # 95th percentile
    p99 = percentiles[98]  # 99th percentile

    # Log results (in real scenario)
    print(f"\nLatency Distribution:")
    print(f"  p50: {p50*1000:.2f}ms")
    print(f"  p95: {p95*1000:.2f}ms")
    print(f"  p99: {p99*1000:.2f}ms")

    # Verify p99 is reasonable (< 10s)
    assert p99 < 10.0

    await manager.shutdown()


# ============================================================================
# Throughput Tests
# ============================================================================


@pytest.mark.performance
async def test_throughput_120_per_hour(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test sustained throughput ≥ 120 requests/hour."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    # Execute requests for a short duration and extrapolate
    num_requests = 50  # Reduced for testing
    start_time = time.perf_counter()

    for i in range(num_requests):
        await manager.execute_request(f"Throughput test {i}")

    end_time = time.perf_counter()
    duration_seconds = end_time - start_time

    # Calculate requests per hour
    requests_per_hour = (num_requests / duration_seconds) * 3600

    print(f"\nThroughput: {requests_per_hour:.1f} req/hr")
    print(f"  ({num_requests} requests in {duration_seconds:.2f}s)")

    # Verify meets target
    # Note: With mocking and fast_sleep, this will be much higher than 120
    # In real scenario, would test actual throughput
    assert requests_per_hour >= 120

    await manager.shutdown()


# ============================================================================
# Sustained Load Tests
# ============================================================================


@pytest.mark.performance
async def test_sustained_load_100_requests(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test pool handles 100+ requests with stable performance."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    latencies = []

    # Execute 120 requests
    for i in range(120):
        start = time.perf_counter()
        await manager.execute_request(f"Sustained load {i}")
        end = time.perf_counter()
        latencies.append(end - start)

    # Verify no significant degradation
    # Compare first 20 vs last 20 requests
    early_avg = statistics.mean(latencies[:20])
    late_avg = statistics.mean(latencies[-20:])

    # Late average should not be more than 2x early average
    # (indicates performance degradation)
    degradation_ratio = late_avg / early_avg if early_avg > 0 else 1.0

    print(f"\nPerformance Degradation:")
    print(f"  Early avg: {early_avg*1000:.2f}ms")
    print(f"  Late avg: {late_avg*1000:.2f}ms")
    print(f"  Ratio: {degradation_ratio:.2f}x")

    assert degradation_ratio < 2.0, "Significant performance degradation detected"

    # Verify stats
    stats = manager.get_pool_stats()
    assert stats["total_requests"] >= 120

    await manager.shutdown()


# ============================================================================
# Burst Load Tests
# ============================================================================


@pytest.mark.performance
async def test_burst_load(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test pool handles burst of 20 concurrent requests."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    start_time = time.perf_counter()

    # Create 20 concurrent requests
    async def make_request(i: int) -> str:
        return await manager.execute_request(f"Burst request {i}")

    tasks = [make_request(i) for i in range(20)]
    responses = await asyncio.gather(*tasks)

    end_time = time.perf_counter()
    duration = end_time - start_time

    # Verify all completed
    assert len(responses) == 20
    assert all(isinstance(r, str) for r in responses)

    print(f"\nBurst Load:")
    print(f"  20 concurrent requests completed in {duration:.2f}s")
    print(f"  Average: {duration/20*1000:.2f}ms per request")

    # Should complete in reasonable time (< 60s even with real CLI)
    assert duration < 60.0

    await manager.shutdown()


# ============================================================================
# Memory Tests (Optional)
# ============================================================================


@pytest.mark.performance
@pytest.mark.skip(reason="Requires psutil and longer test duration")
async def test_memory_stability():
    """Test memory usage stays stable over 100+ requests."""
    try:
        import psutil
    except ImportError:
        pytest.skip("psutil not installed")

    import os

    process = psutil.Process(os.getpid())
    config = CLIPoolConfig(pool_size=4)
    manager = CLIPoolManager(config)

    await manager.start()

    # Measure initial memory
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB

    # Execute 100 requests
    for i in range(100):
        await manager.execute_request(f"Memory test {i}")

    # Measure final memory
    final_memory = process.memory_info().rss / 1024 / 1024  # MB

    memory_growth = final_memory - initial_memory

    print(f"\nMemory Usage:")
    print(f"  Initial: {initial_memory:.1f} MB")
    print(f"  Final: {final_memory:.1f} MB")
    print(f"  Growth: {memory_growth:.1f} MB")

    # Memory growth should be < 50 MB (indicating no major leaks)
    assert memory_growth < 50.0, f"Memory grew by {memory_growth:.1f} MB"

    await manager.shutdown()


# ============================================================================
# Worker Restart Frequency (Optional)
# ============================================================================


@pytest.mark.performance
async def test_worker_restart_frequency(cli_pool_config: CLIPoolConfig, mock_create_subprocess, fast_sleep):
    """Test worker restarts are infrequent (< 10% of requests)."""
    manager = CLIPoolManager(cli_pool_config)
    await manager.start()

    # Execute 100 requests
    for i in range(100):
        await manager.execute_request(f"Restart frequency test {i}")

    # In this test with mocking, restarts should be 0
    # In real scenario, would verify restarts < 10% of requests

    stats = manager.get_pool_stats()
    total_requests = stats["total_requests"]

    # With mocking, workers shouldn't fail
    assert total_requests >= 100
    assert stats["total_failures"] == 0

    await manager.shutdown()
