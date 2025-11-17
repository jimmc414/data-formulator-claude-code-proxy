# Integration and Performance Testing Guide

**Last Updated**: 2025-11-15
**Phase**: 3 - Data Formulator HTTP Client
**Status**: Complete

---

## Overview

This guide covers how to run integration tests and performance benchmarks for the DataFormulatorClient. These tests validate the HTTP client against a real Data Formulator server and measure performance characteristics.

---

## Prerequisites

### 1. Data Formulator Server

The server must be running on `localhost:5000` before running tests.

**Start the server:**

```bash
# Option 1: Using Python directly (recommended if conda issues)
cd /mnt/c/python/data-formulator-claude-code-proxy
/home/jim/miniconda3/envs/data-formulator/bin/python -m py-src.data_formulator.app --port 5000 --dev

# Option 2: Using conda environment
conda activate data-formulator
cd /mnt/c/python/data-formulator-claude-code-proxy
./local_server.sh
```

**Verify server is running:**

```bash
curl http://localhost:5000/api/hello
# Should return a Vega-Lite chart spec
```

### 2. API Key Configuration

Set the `ANTHROPIC_API_KEY` environment variable:

**For Claude Code:**
```bash
export ANTHROPIC_API_KEY="999999999999999999999999999999999999"
```

**For Anthropic API:**
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-..."
```

The client **auto-detects** the environment:
- If API key is all 9s → Uses Claude Code configuration
- Otherwise → Uses standard Anthropic API configuration

### 3. Python Environment

Ensure all dependencies are installed:

```bash
cd /mnt/c/python/data-formulator-claude-code-proxy
poetry install
# or
pip install -e .
```

---

## Running Tests

### Integration Tests (10 tests)

**Run all integration tests:**
```bash
pytest tests/integration/test_client_integration.py -v -m integration
```

**Run specific test:**
```bash
pytest tests/integration/test_client_integration.py::test_full_lifecycle_workflow -v
```

**Run with detailed logging:**
```bash
pytest tests/integration/test_client_integration.py -v -s -m integration --log-cli-level=INFO
```

**Skip tests if prerequisites missing:**
The tests automatically skip if:
- `ANTHROPIC_API_KEY` is not set
- Data Formulator server is not running

### Performance Benchmarks (4 tests)

**Run all performance benchmarks:**
```bash
pytest tests/performance/test_client_performance.py -v -m performance
```

**Run specific benchmark:**
```bash
pytest tests/performance/test_client_performance.py::test_upload_latency_benchmark -v -s
```

**Run sustained load test (slow):**
```bash
pytest tests/performance/test_client_performance.py::test_sustained_load_stability -v -s -m slow
```

**View detailed performance output:**
```bash
pytest tests/performance/test_client_performance.py -v -s --log-cli-level=INFO
```

### Run All Tests Together

```bash
pytest tests/integration/test_client_integration.py tests/performance/test_client_performance.py -v
```

---

## Test Categories

### Integration Tests

| Test Name | Description | Duration |
|-----------|-------------|----------|
| `test_full_lifecycle_workflow` | Complete workflow: start → upload → transform → visualize → cleanup | ~30s |
| `test_multi_turn_transformation` | Multi-turn refinement with dialog continuity | ~45s |
| `test_file_upload_formats` | Upload CSV and JSON files | ~15s |
| `test_concurrent_transformations` | 5 concurrent transformations | ~60s |
| `test_session_persistence` | Session recovery across client instances | ~20s |
| `test_table_operations_crud` | CRUD operations on tables | ~20s |
| `test_large_file_upload` | Upload 10K row CSV file | ~10s |
| `test_error_handling_real_api` | Error scenarios and helpful messages | ~10s |
| `test_visualization_generation` | Generate different chart types | ~45s |
| `test_health_check_and_config` | Health check and config retrieval | ~5s |

**Total Duration**: ~4-5 minutes

### Performance Benchmarks

| Benchmark Name | Description | Duration |
|----------------|-------------|----------|
| `test_upload_latency_benchmark` | Upload latency for small/medium/large files | ~1-2 min |
| `test_transformation_throughput` | 20 transformations, measure throughput | ~5-8 min |
| `test_concurrent_load_performance` | 10 concurrent transformations | ~2-3 min |
| `test_sustained_load_stability` | 50 transformations for stability | ~10-15 min |

**Total Duration**: ~20-30 minutes

---

## Understanding Test Output

### Integration Test Output

```bash
tests/integration/test_client_integration.py::test_full_lifecycle_workflow PASSED [10%]

INFO Running full lifecycle test with Claude Code
INFO Client started with session: abc123...
INFO Uploaded file, table created: sales_small
INFO Schema retrieved: 5 columns
INFO Transformation successful: 3 rows returned
INFO Visualization generated: bar chart
INFO Client shutdown successfully
```

### Performance Benchmark Output

```bash
================================================================================
UPLOAD LATENCY BENCHMARK RESULTS (Claude Code)
================================================================================
SMALL (3.6 KB):
  Mean:   1250.50ms
  Median: 1200.25ms
  Min:    1100.00ms
  Max:    1450.75ms

MEDIUM (37.0 KB):
  Mean:   2150.30ms
  Median: 2100.00ms
  Min:    2000.50ms
  Max:    2350.75ms

LARGE (377.0 KB):
  Mean:   5250.20ms
  Median: 5200.00ms
  Min:    5000.00ms
  Max:    5550.40ms
================================================================================
```

---

## Environment-Specific Behavior

### Claude Code Environment

**Characteristics:**
- API key: all 9s (e.g., `999999999999999999999999999999999999`)
- Detected automatically
- Logged as: `"Running test with Claude Code"`

**Example:**
```bash
export ANTHROPIC_API_KEY="999999999999999999999999999999999999"
pytest tests/integration/test_client_integration.py -v
# Output: "Running full lifecycle test with Claude Code"
```

### Anthropic API Environment

**Characteristics:**
- API key: standard format (e.g., `sk-ant-api03-...`)
- Detected automatically
- Logged as: `"Running test with Anthropic API"`

**Example:**
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-xxxxx"
pytest tests/integration/test_client_integration.py -v
# Output: "Running full lifecycle test with Anthropic API"
```

---

## Troubleshooting

### Tests are Skipped

**Issue**: All tests show as `SKIPPED`

**Cause**: Prerequisites not met

**Solutions:**
1. **Missing API key:**
   ```bash
   export ANTHROPIC_API_KEY="999999999999999999999999999999999999"
   ```

2. **Server not running:**
   ```bash
   # Start Data Formulator server
   cd /mnt/c/python/data_formulator
   /home/jim/miniconda3/envs/data-formulator/bin/python -m py-src.data_formulator.app --port 5000 --dev
   ```

3. **Verify server health:**
   ```bash
   curl http://localhost:5000/api/hello
   ```

### Tests Timeout

**Issue**: Tests hang or timeout after 60 seconds

**Possible Causes:**
- Data Formulator server is slow or unresponsive
- Network issues
- API rate limiting

**Solutions:**
1. Restart Data Formulator server
2. Check server logs for errors
3. Verify API key is valid
4. Reduce timeout in test configuration (not recommended)

### Transformation Errors

**Issue**: Transformations fail with error messages

**Possible Causes:**
- Invalid API key
- LLM service unavailable
- Malformed instructions

**Solutions:**
1. Verify API key is correct:
   ```bash
   echo $ANTHROPIC_API_KEY
   ```

2. Check Data Formulator server logs
3. Try simpler transformation instruction
4. Verify model configuration in client

### File Not Found Errors

**Issue**: `FileNotFoundError: File not found: tests/data/sales_small.csv`

**Solution:**
Ensure test data files exist:
```bash
ls -lh tests/data/
# Should show: sales_small.csv, sales_medium.csv, sales_large.csv, products.json
```

If missing, regenerate test data (see `tests/data/README.md`)

---

## Test Data

Test data files are located in `tests/data/`:

| File | Size | Rows | Purpose |
|------|------|------|---------|
| `sales_small.csv` | 3.6 KB | 100 | Quick tests, basic validation |
| `sales_medium.csv` | 37 KB | 1,000 | Standard transformations, visualizations |
| `sales_large.csv` | 377 KB | 10,000 | Large file upload, performance testing |
| `products.json` | 1.5 KB | 10 | JSON upload testing |

**Schema (CSV files):**
- `date` (string): Date in YYYY-MM-DD format
- `product` (string): Product name
- `revenue` (float): Revenue in USD
- `quantity` (integer): Units sold
- `region` (string): Sales region

**Schema (JSON file):**
- `id` (integer): Product ID
- `name` (string): Product name
- `category` (string): Product category
- `price` (float): Price in USD
- `stock` (integer): Stock level
- `supplier` (string): Supplier name

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  integration-tests:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e .
          pip install pytest pytest-asyncio

      - name: Start Data Formulator Server
        run: |
          python -m py-src.data_formulator.app --port 5000 --dev &
          sleep 10  # Wait for server to start

      - name: Run Integration Tests
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          pytest tests/integration/test_client_integration.py -v -m integration
```

---

## Expected Performance Baselines

### Upload Latency (Claude Code)

| File Size | Expected Latency |
|-----------|------------------|
| Small (3.6 KB, 100 rows) | 1-2s |
| Medium (37 KB, 1K rows) | 2-4s |
| Large (377 KB, 10K rows) | 5-8s |

### Transformation Throughput

- **Expected**: 3-6 transformations/minute
- **Depends on**: LLM response time, transformation complexity

### Concurrent Performance

- **10 concurrent requests**: Should complete in <60s
- **Success rate**: >95%
- **No deadlocks**: All requests complete

### Sustained Load

- **50 transformations**: Should complete without errors
- **Performance degradation**: <20% increase in latency
- **Memory**: Should remain stable

---

## Contributing

When adding new integration tests:

1. Add `@pytest.mark.integration` decorator
2. Use `integration_client` fixture
3. Include comprehensive docstrings
4. Log environment type: `log.info(f"Running test with {env_type}")`
5. Clean up resources (delete tables)
6. Handle both Claude Code and Anthropic API environments

When adding new performance benchmarks:

1. Add `@pytest.mark.performance` decorator
2. Add `@pytest.mark.slow` if duration >5 minutes
3. Measure and report key metrics (latency, throughput, etc.)
4. Log results with clear formatting
5. Include statistical analysis (p50, p95, p99)
6. Document expected baselines

---

## Additional Resources

- **API Documentation**: `docs/data_formulator_api.md`
- **Client Implementation**: `src/client/data_formulator.py`
- **Unit Tests**: `tests/unit/client/test_data_formulator.py`
- **Phase 3 Checkpoint**: `docs/PHASE_3_CHECKPOINT_2025-11-15.md`

---

**Questions or Issues?**

Open an issue on GitHub with:
- Test name that failed
- Complete error message
- Environment details (Claude Code vs Anthropic API)
- Server logs (if available)
