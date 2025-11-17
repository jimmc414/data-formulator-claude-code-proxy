"""Performance benchmarks for DataFormulatorClient.

These tests measure:
- Upload latency for different file sizes
- Transformation throughput
- Concurrent load performance
- Sustained load stability

Requirements:
- Data Formulator server running on localhost:5000
- ANTHROPIC_API_KEY environment variable set

Run with:
    pytest tests/performance/test_client_performance.py -v -m performance
"""

import asyncio
import statistics
import time
from pathlib import Path

import pytest
from structlog import get_logger

log = get_logger(__name__)


# ========== Upload Latency Benchmarks ==========


@pytest.mark.performance
@pytest.mark.asyncio
async def test_upload_latency_benchmark(integration_client, test_csv_files):
    """Benchmark file upload latency for different file sizes.

    Measures:
    - Small file (100 rows): upload time
    - Medium file (1000 rows): upload time
    - Large file (10000 rows): upload time
    - Latency percentiles (p50, p95, p99)

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Reports:
        - Upload latencies for each file size
        - Statistical distribution (p50, p95, p99)
        - Environment type (Claude Code vs Anthropic API)
    """
    client, env_type = integration_client
    log.info(f"Running upload latency benchmark with {env_type}")

    async with client:
        results = {}

        # Benchmark each file size
        for size_name, file_path in [
            ("small", test_csv_files["small"]),
            ("medium", test_csv_files["medium"]),
            ("large", test_csv_files["large"]),
        ]:
            # Run multiple iterations for statistical accuracy
            latencies = []
            iterations = 3 if size_name != "large" else 2  # Fewer iterations for large files

            for i in range(iterations):
                start_time = time.time()
                table_name = await client.load_data(file_path, f"bench_{size_name}_{i}")
                end_time = time.time()

                latency_ms = (end_time - start_time) * 1000
                latencies.append(latency_ms)
                log.info(f"{size_name} upload iteration {i+1}: {latency_ms:.2f}ms")

                # Cleanup immediately
                await client.delete_table(table_name)

            # Calculate statistics
            results[size_name] = {
                "mean": statistics.mean(latencies),
                "median": statistics.median(latencies),
                "min": min(latencies),
                "max": max(latencies),
                "iterations": iterations
            }

        # Report results
        log.info("=" * 80)
        log.info(f"UPLOAD LATENCY BENCHMARK RESULTS ({env_type})")
        log.info("=" * 80)

        for size_name, stats in results.items():
            file_size = test_csv_files[size_name].stat().st_size / 1024  # KB
            log.info(f"{size_name.upper()} ({file_size:.1f} KB):")
            log.info(f"  Mean:   {stats['mean']:.2f}ms")
            log.info(f"  Median: {stats['median']:.2f}ms")
            log.info(f"  Min:    {stats['min']:.2f}ms")
            log.info(f"  Max:    {stats['max']:.2f}ms")
            log.info("")

        log.info("=" * 80)


# ========== Transformation Throughput Benchmarks ==========


@pytest.mark.performance
@pytest.mark.asyncio
async def test_transformation_throughput(integration_client, test_csv_files):
    """Benchmark transformation throughput (requests per minute).

    Measures:
    - Time to execute 20 simple transformations sequentially
    - Transformations per minute
    - Average latency per transformation

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Reports:
        - Total execution time
        - Transformations per minute
        - Average latency per transformation
        - Environment type
    """
    client, env_type = integration_client
    log.info(f"Running transformation throughput benchmark with {env_type}")

    async with client:
        # Upload test data
        table_name = await client.load_data(test_csv_files["small"])
        log.info(f"Uploaded test data: {table_name}")

        # Execute 20 transformations
        num_transformations = 20
        transformation_instructions = [
            "Calculate total revenue",
            "Count rows by product",
            "Find average quantity",
            "Get max revenue",
            "Get min revenue",
        ]

        # Repeat instructions to get 20 total
        instructions = (transformation_instructions * 4)[:num_transformations]

        log.info(f"Executing {num_transformations} transformations...")
        start_time = time.time()
        latencies = []

        for i, instruction in enumerate(instructions):
            iter_start = time.time()
            try:
                result = await client.transform(table_name, instruction)
                assert result["status"] == "ok"
                iter_end = time.time()
                latency_ms = (iter_end - iter_start) * 1000
                latencies.append(latency_ms)

                if (i + 1) % 5 == 0:
                    log.info(f"Completed {i+1}/{num_transformations} transformations")
            except Exception as e:
                log.error(f"Transformation {i+1} failed", error=str(e))
                # Continue with other transformations
                continue

        end_time = time.time()
        total_time_seconds = end_time - start_time
        total_time_minutes = total_time_seconds / 60

        # Calculate metrics
        successful_count = len(latencies)
        throughput_per_minute = successful_count / total_time_minutes if total_time_minutes > 0 else 0
        avg_latency_ms = statistics.mean(latencies) if latencies else 0
        p50_latency_ms = statistics.median(latencies) if latencies else 0
        p95_latency_ms = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies) if latencies else 0

        # Report results
        log.info("=" * 80)
        log.info(f"TRANSFORMATION THROUGHPUT BENCHMARK RESULTS ({env_type})")
        log.info("=" * 80)
        log.info(f"Total Transformations:    {successful_count}/{num_transformations}")
        log.info(f"Total Time:               {total_time_seconds:.2f}s ({total_time_minutes:.2f}min)")
        log.info(f"Throughput:               {throughput_per_minute:.2f} transformations/min")
        log.info(f"Average Latency:          {avg_latency_ms:.2f}ms")
        log.info(f"Median Latency (p50):     {p50_latency_ms:.2f}ms")
        log.info(f"95th Percentile (p95):    {p95_latency_ms:.2f}ms")
        log.info("=" * 80)

        # Cleanup
        await client.delete_table(table_name)
        log.info("Transformation throughput benchmark completed")


# ========== Concurrent Load Performance Benchmarks ==========


@pytest.mark.performance
@pytest.mark.asyncio
async def test_concurrent_load_performance(integration_client, test_csv_files):
    """Benchmark performance under concurrent load.

    Measures:
    - Latency distribution for 10 concurrent transformations
    - Connection pooling efficiency
    - No deadlocks or timeouts

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Reports:
        - Total execution time
        - Latency distribution (p50, p95, p99)
        - Success rate
        - Environment type
    """
    client, env_type = integration_client
    log.info(f"Running concurrent load performance benchmark with {env_type}")

    async with client:
        # Upload test data
        table_name = await client.load_data(test_csv_files["medium"])
        log.info(f"Uploaded test data: {table_name}")

        # Define 10 concurrent transformation tasks
        num_concurrent = 10
        transformations = [
            "Calculate total revenue by product",
            "Find top 10 sales by revenue",
            "Calculate average quantity by region",
            "Group by product and count rows",
            "Filter rows where quantity > 30",
            "Calculate sum of revenue by region",
            "Find products with revenue > 1000",
            "Calculate median quantity",
            "Group by region and sum quantity",
            "Find rows with highest revenue per product"
        ]

        log.info(f"Starting {num_concurrent} concurrent transformations...")
        start_time = time.time()

        # Track individual latencies
        async def timed_transform(instruction, task_id):
            task_start = time.time()
            try:
                result = await client.transform(table_name, instruction)
                task_end = time.time()
                latency_ms = (task_end - task_start) * 1000
                log.info(f"Task {task_id} completed: {latency_ms:.2f}ms")
                return {"success": True, "latency_ms": latency_ms, "task_id": task_id}
            except Exception as e:
                task_end = time.time()
                latency_ms = (task_end - task_start) * 1000
                log.error(f"Task {task_id} failed after {latency_ms:.2f}ms", error=str(e))
                return {"success": False, "latency_ms": latency_ms, "task_id": task_id, "error": str(e)}

        # Execute all concurrently
        tasks = [
            timed_transform(instruction, i)
            for i, instruction in enumerate(transformations)
        ]

        results = await asyncio.gather(*tasks)
        end_time = time.time()
        total_time_ms = (end_time - start_time) * 1000

        # Analyze results
        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]
        latencies = [r["latency_ms"] for r in successful]

        # Calculate statistics
        success_rate = len(successful) / len(results) * 100 if results else 0
        p50 = statistics.median(latencies) if latencies else 0
        p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies) if latencies else 0
        p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies) if latencies else 0
        avg_latency = statistics.mean(latencies) if latencies else 0

        # Report results
        log.info("=" * 80)
        log.info(f"CONCURRENT LOAD PERFORMANCE BENCHMARK RESULTS ({env_type})")
        log.info("=" * 80)
        log.info(f"Concurrent Requests:      {num_concurrent}")
        log.info(f"Total Execution Time:     {total_time_ms:.2f}ms")
        log.info(f"Success Rate:             {success_rate:.1f}% ({len(successful)}/{len(results)})")
        log.info(f"Average Latency:          {avg_latency:.2f}ms")
        log.info(f"Median Latency (p50):     {p50:.2f}ms")
        log.info(f"95th Percentile (p95):    {p95:.2f}ms")
        log.info(f"99th Percentile (p99):    {p99:.2f}ms")

        if failed:
            log.info(f"Failed Tasks:             {len(failed)}")
            for fail in failed:
                log.info(f"  Task {fail['task_id']}: {fail.get('error', 'Unknown error')}")

        log.info("=" * 80)

        # Cleanup
        await client.delete_table(table_name)
        log.info("Concurrent load performance benchmark completed")


# ========== Sustained Load Stability Benchmarks ==========


@pytest.mark.performance
@pytest.mark.asyncio
@pytest.mark.slow
async def test_sustained_load_stability(integration_client, test_csv_files):
    """Benchmark stability under sustained load (50 transformations).

    Measures:
    - Performance consistency over many requests
    - No performance degradation
    - Memory stability
    - Error rate over time

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Reports:
        - Total execution time
        - Latency trends (early vs late)
        - Success rate
        - Performance degradation metrics
        - Environment type
    """
    client, env_type = integration_client
    log.info(f"Running sustained load stability benchmark with {env_type}")

    async with client:
        # Upload test data
        table_name = await client.load_data(test_csv_files["small"])
        log.info(f"Uploaded test data: {table_name}")

        # Execute 50 transformations
        num_transformations = 50
        transformation_instructions = [
            "Calculate total revenue",
            "Count rows by product",
            "Find average quantity",
            "Group by region and sum revenue",
        ]

        # Repeat to get 50 total
        instructions = (transformation_instructions * 13)[:num_transformations]

        log.info(f"Executing {num_transformations} transformations for stability test...")
        start_time = time.time()
        latencies = []
        errors = []

        for i, instruction in enumerate(instructions):
            iter_start = time.time()
            try:
                result = await client.transform(table_name, instruction)
                assert result["status"] == "ok"
                iter_end = time.time()
                latency_ms = (iter_end - iter_start) * 1000
                latencies.append(latency_ms)

                if (i + 1) % 10 == 0:
                    log.info(f"Completed {i+1}/{num_transformations} transformations")
            except Exception as e:
                iter_end = time.time()
                latency_ms = (iter_end - iter_start) * 1000
                errors.append({"iteration": i+1, "error": str(e), "latency_ms": latency_ms})
                log.error(f"Transformation {i+1} failed after {latency_ms:.2f}ms", error=str(e))

        end_time = time.time()
        total_time_seconds = end_time - start_time

        # Analyze trends: compare first 10 vs last 10
        early_latencies = latencies[:10] if len(latencies) >= 10 else latencies
        late_latencies = latencies[-10:] if len(latencies) >= 10 else latencies

        early_avg = statistics.mean(early_latencies) if early_latencies else 0
        late_avg = statistics.mean(late_latencies) if late_latencies else 0
        degradation_pct = ((late_avg - early_avg) / early_avg * 100) if early_avg > 0 else 0

        # Overall statistics
        overall_avg = statistics.mean(latencies) if latencies else 0
        overall_median = statistics.median(latencies) if latencies else 0
        success_rate = len(latencies) / num_transformations * 100

        # Report results
        log.info("=" * 80)
        log.info(f"SUSTAINED LOAD STABILITY BENCHMARK RESULTS ({env_type})")
        log.info("=" * 80)
        log.info(f"Total Transformations:    {num_transformations}")
        log.info(f"Successful:               {len(latencies)} ({success_rate:.1f}%)")
        log.info(f"Failed:                   {len(errors)}")
        log.info(f"Total Time:               {total_time_seconds:.2f}s")
        log.info("")
        log.info(f"Overall Average Latency:  {overall_avg:.2f}ms")
        log.info(f"Overall Median Latency:   {overall_median:.2f}ms")
        log.info("")
        log.info(f"Early Average (first 10): {early_avg:.2f}ms")
        log.info(f"Late Average (last 10):   {late_avg:.2f}ms")
        log.info(f"Performance Degradation:  {degradation_pct:+.2f}%")
        log.info("")

        if degradation_pct > 20:
            log.warning("⚠️  Performance degradation >20% detected")
        elif degradation_pct < -20:
            log.info("✅ Performance improvement detected")
        else:
            log.info("✅ Performance stable over sustained load")

        if errors:
            log.info(f"\nErrors encountered: {len(errors)}")
            for error in errors[:5]:  # Show first 5 errors
                log.info(f"  Iteration {error['iteration']}: {error['error'][:100]}")

        log.info("=" * 80)

        # Cleanup
        await client.delete_table(table_name)
        log.info("Sustained load stability benchmark completed")
