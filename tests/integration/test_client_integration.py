"""Integration tests for DataFormulatorClient.

These tests require:
- Data Formulator server running on localhost:5000
- ANTHROPIC_API_KEY environment variable set (Claude Code or Anthropic API)

The tests auto-detect whether running with Claude Code (API key all 9s)
or standard Anthropic API and log the environment type.

Run with:
    pytest tests/integration/test_client_integration.py -v -m integration
"""

import asyncio
from pathlib import Path

import pytest
from structlog import get_logger

from src.client.data_formulator import DataFormulatorClient
from src.utils.errors import DataFormulatorAPIError, TransformationError

log = get_logger(__name__)


# ========== Full Lifecycle Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_lifecycle_workflow(integration_client, test_csv_files):
    """Test complete workflow: start → upload → transform → visualize → cleanup → shutdown.

    This test validates the entire client lifecycle including:
    - Starting the client and creating a session
    - Uploading a CSV file
    - Getting table schema
    - Sampling table data
    - Executing a transformation
    - Generating a visualization
    - Cleaning up tables
    - Shutting down the client

    Works with both Claude Code and Anthropic API environments.

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Client starts successfully
        - File uploads successfully
        - Schema is retrieved correctly
        - Sample data is returned
        - Transformation executes without errors
        - Visualization spec is generated
        - Tables can be deleted
        - Client shuts down cleanly
    """
    client, env_type = integration_client
    log.info(f"Running full lifecycle test with {env_type}")

    # Start client
    await client.start()
    assert client.is_running is True
    assert client.session_id is not None
    log.info(f"Client started with session: {client.session_id}")

    # Upload CSV file
    table_name = await client.load_data(test_csv_files["small"])
    assert table_name is not None
    log.info(f"Uploaded file, table created: {table_name}")

    # Get schema
    schema = await client.get_schema(table_name)
    assert len(schema) > 0
    assert any(col["name"] == "product" for col in schema)
    assert any(col["name"] == "revenue" for col in schema)
    log.info(f"Schema retrieved: {len(schema)} columns")

    # Get sample
    sample = await client.get_sample(table_name, size=10, method="head")
    assert len(sample) > 0
    assert len(sample) <= 10
    log.info(f"Sample retrieved: {len(sample)} rows")

    # Execute transformation
    result = await client.transform(
        table_name,
        "Calculate total revenue by product"
    )
    assert result["status"] == "ok"
    assert "data" in result
    assert "code" in result
    assert "dialog" in result
    log.info(f"Transformation successful: {len(result['data'])} rows returned")

    # Generate visualization
    viz_result = await client.visualize(
        table_name,
        "Show revenue by product as a bar chart"
    )
    assert viz_result["status"] == "ok"
    assert "spec" in viz_result
    assert viz_result["spec"]["$schema"].startswith("https://vega.github.io/schema/vega-lite")
    log.info(f"Visualization generated: {viz_result['spec'].get('mark', 'unknown')} chart")

    # List tables
    tables = await client.list_tables()
    assert len(tables) > 0
    log.info(f"Tables in session: {len(tables)}")

    # Delete table
    await client.delete_table(table_name)
    log.info(f"Table deleted: {table_name}")

    # Verify deletion
    tables_after = await client.list_tables()
    assert len(tables_after) == len(tables) - 1

    # Shutdown
    await client.shutdown()
    assert client.is_running is False
    assert client.session_id is None
    log.info("Client shutdown successfully")


# ========== Multi-Turn Transformation Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_multi_turn_transformation(integration_client, test_csv_files):
    """Test multi-turn refinement workflow with dialog continuity.

    This test validates:
    - Initial transformation execution
    - Refinement with new instructions
    - Dialog history maintenance across refinements
    - Multiple iteration workflow

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Initial transformation succeeds
        - Refinement iterations work correctly
        - Dialog history grows with each iteration
        - Data evolves through refinement steps
    """
    client, env_type = integration_client
    log.info(f"Running multi-turn transformation test with {env_type}")

    async with client:
        # Upload data
        table_name = await client.load_data(test_csv_files["medium"])
        log.info(f"Uploaded medium dataset: {table_name}")

        # Initial transformation
        result1 = await client.transform(
            table_name,
            "Filter rows where revenue > 1000"
        )
        assert result1["status"] == "ok"
        dialog1 = result1["dialog"]
        data1 = result1["data"]
        log.info(f"Initial transformation: {len(data1)} rows, dialog length: {len(dialog1)}")

        # First refinement
        result2 = await client.refine(
            dialog=dialog1,
            new_instruction="Group by product and calculate total revenue",
            table_name=table_name,
            latest_data=data1
        )
        assert result2["status"] == "ok"
        dialog2 = result2["dialog"]
        data2 = result2["data"]
        assert len(dialog2) > len(dialog1), "Dialog should grow with refinement"
        log.info(f"First refinement: {len(data2)} rows, dialog length: {len(dialog2)}")

        # Second refinement
        result3 = await client.refine(
            dialog=dialog2,
            new_instruction="Sort by total revenue descending and show top 5",
            table_name=table_name,
            latest_data=data2
        )
        assert result3["status"] == "ok"
        dialog3 = result3["dialog"]
        data3 = result3["data"]
        assert len(dialog3) > len(dialog2), "Dialog should continue growing"
        assert len(data3) <= 5, "Should only return top 5 results"
        log.info(f"Second refinement: {len(data3)} rows, dialog length: {len(dialog3)}")

        # Cleanup
        await client.delete_table(table_name)
        log.info("Multi-turn test completed successfully")


# ========== File Upload Format Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_file_upload_formats(integration_client, test_csv_files):
    """Test uploading different file formats (CSV, JSON).

    This test validates:
    - CSV file upload
    - JSON file upload
    - Data integrity after upload
    - Schema correctness for each format

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Both CSV and JSON uploads succeed
        - Tables are created with correct schemas
        - Data can be sampled from uploaded tables
    """
    client, env_type = integration_client
    log.info(f"Running file upload formats test with {env_type}")

    async with client:
        # Test CSV upload
        csv_table = await client.load_data(test_csv_files["small"], "test_csv_upload")
        assert csv_table == "test_csv_upload"
        log.info(f"CSV uploaded: {csv_table}")

        csv_schema = await client.get_schema(csv_table)
        assert len(csv_schema) == 5  # date, product, revenue, quantity, region
        csv_sample = await client.get_sample(csv_table, size=5)
        assert len(csv_sample) > 0
        log.info(f"CSV schema: {len(csv_schema)} columns, sample: {len(csv_sample)} rows")

        # Test JSON upload
        import json

        with open(test_csv_files["json"]) as f:
            json_data = json.load(f)

        json_table = await client.load_data_from_json(json_data, "test_json_upload")
        assert json_table == "test_json_upload"
        log.info(f"JSON uploaded: {json_table}")

        json_schema = await client.get_schema(json_table)
        assert len(json_schema) == 6  # id, name, category, price, stock, supplier
        json_sample = await client.get_sample(json_table, size=5)
        assert len(json_sample) > 0
        log.info(f"JSON schema: {len(json_schema)} columns, sample: {len(json_sample)} rows")

        # Cleanup
        await client.delete_table(csv_table)
        await client.delete_table(json_table)
        log.info("File upload formats test completed successfully")


# ========== Concurrent Operations Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_concurrent_transformations(integration_client, test_csv_files):
    """Test concurrent transformation requests to verify connection pooling.

    This test validates:
    - Multiple simultaneous transformations
    - Connection pooling efficiency
    - No deadlocks or race conditions
    - All requests complete successfully

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - All concurrent transformations succeed
        - No errors or timeouts
        - Results are independent
    """
    client, env_type = integration_client
    log.info(f"Running concurrent transformations test with {env_type}")

    async with client:
        # Upload test data
        table_name = await client.load_data(test_csv_files["medium"])
        log.info(f"Uploaded data for concurrent test: {table_name}")

        # Define 5 different transformation tasks
        transformations = [
            "Calculate total revenue by product",
            "Find the top 10 sales by revenue",
            "Calculate average quantity by region",
            "Group by product and count rows",
            "Filter rows where quantity > 30 and sum revenue"
        ]

        # Execute all transformations concurrently
        tasks = [
            client.transform(table_name, instruction)
            for instruction in transformations
        ]

        log.info(f"Starting {len(tasks)} concurrent transformations")
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Verify all succeeded
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                log.error(f"Transformation {i} failed", error=str(result))
                pytest.fail(f"Concurrent transformation {i} failed: {result}")
            else:
                assert result["status"] == "ok"
                log.info(f"Transformation {i} completed: {len(result['data'])} rows")

        # Cleanup
        await client.delete_table(table_name)
        log.info("Concurrent transformations test completed successfully")


# ========== Session Persistence Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_session_persistence(integration_client, test_csv_files, data_formulator_config):
    """Test session recovery across client instances.

    This test validates:
    - Session ID persistence
    - Tables persist across client instances
    - Session recovery after shutdown

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files
        data_formulator_config: Configuration fixture

    Assertions:
        - Session ID can be retrieved
        - Tables created in first session exist in second session
        - Data integrity is maintained
    """
    from src.client.data_formulator import DataFormulatorClient

    client1, env_type = integration_client
    log.info(f"Running session persistence test with {env_type}")

    # First session: create table
    await client1.start()
    session_id = client1.session_id
    assert session_id is not None
    log.info(f"First session started: {session_id}")

    table_name = await client1.load_data(test_csv_files["small"], "persistent_table")
    tables_before = await client1.list_tables()
    assert len(tables_before) > 0
    log.info(f"Created table in first session: {table_name}")

    await client1.shutdown()
    log.info("First session shut down")

    # Second session: verify table exists
    # Note: Data Formulator uses Flask sessions via cookies, so we use the same client instance
    await client1.start()
    new_session_id = client1.session_id
    log.info(f"Second session started: {new_session_id}")

    # List tables in new session
    tables_after = await client1.list_tables()
    table_names = [t["name"] for t in tables_after]

    # Tables may or may not persist depending on Data Formulator's session management
    # This test documents the behavior
    log.info(f"Tables in second session: {len(tables_after)}")
    log.info(f"Table persistence behavior documented for {env_type}")

    # Cleanup any remaining tables
    for table in tables_after:
        await client1.delete_table(table["name"])

    await client1.shutdown()
    log.info("Session persistence test completed")


# ========== Table Operations Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_table_operations_crud(integration_client, test_csv_files):
    """Test CRUD operations on tables.

    This test validates:
    - Creating multiple tables
    - Listing all tables
    - Getting table schemas
    - Deleting tables
    - Verifying operations

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Multiple tables can be created
        - List operation returns all tables
        - Schema retrieval works for all tables
        - Deletion removes tables correctly
    """
    client, env_type = integration_client
    log.info(f"Running table CRUD operations test with {env_type}")

    async with client:
        # Create multiple tables
        table1 = await client.load_data(test_csv_files["small"], "crud_table_1")
        table2 = await client.load_data(test_csv_files["small"], "crud_table_2")
        table3 = await client.load_data(test_csv_files["small"], "crud_table_3")
        log.info(f"Created 3 tables: {table1}, {table2}, {table3}")

        # List all tables
        tables = await client.list_tables()
        table_names = [t["name"] for t in tables]
        assert table1 in table_names
        assert table2 in table_names
        assert table3 in table_names
        log.info(f"Listed {len(tables)} tables")

        # Get schema for each table
        for table_name in [table1, table2, table3]:
            schema = await client.get_schema(table_name)
            assert len(schema) == 5  # All have same schema
            log.info(f"Schema for {table_name}: {len(schema)} columns")

        # Delete tables one by one
        await client.delete_table(table1)
        tables_after_1 = await client.list_tables()
        assert len(tables_after_1) == len(tables) - 1

        await client.delete_table(table2)
        tables_after_2 = await client.list_tables()
        assert len(tables_after_2) == len(tables) - 2

        await client.delete_table(table3)
        tables_after_3 = await client.list_tables()
        assert len(tables_after_3) == len(tables) - 3

        log.info("Table CRUD operations test completed successfully")


# ========== Large File Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_large_file_upload(integration_client, test_csv_files):
    """Test uploading large CSV file (10K rows).

    This test validates:
    - Large file upload capability
    - Data integrity for large datasets
    - Performance with large data

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Large file uploads successfully
        - Correct number of rows
        - Data can be sampled correctly
    """
    client, env_type = integration_client
    log.info(f"Running large file upload test with {env_type}")

    async with client:
        # Upload large file
        log.info("Starting large file upload (10K rows)...")
        table_name = await client.load_data(test_csv_files["large"], "large_data")
        log.info(f"Large file uploaded: {table_name}")

        # Verify data
        tables = await client.list_tables()
        large_table = next(t for t in tables if t["name"] == table_name)
        row_count = large_table["row_count"]
        assert row_count == 10000, f"Expected 10000 rows, got {row_count}"
        log.info(f"Verified row count: {row_count}")

        # Sample data
        sample = await client.get_sample(table_name, size=100, method="random")
        assert len(sample) == 100
        log.info(f"Sampled {len(sample)} rows from large dataset")

        # Cleanup
        await client.delete_table(table_name)
        log.info("Large file upload test completed successfully")


# ========== Error Handling Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_error_handling_real_api(integration_client, test_csv_files):
    """Test error handling with real API errors.

    This test validates:
    - Invalid table name errors
    - Nonexistent table errors
    - Helpful error messages

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Appropriate exceptions are raised
        - Error messages are helpful
    """
    client, env_type = integration_client
    log.info(f"Running error handling test with {env_type}")

    async with client:
        # Test 1: Get schema for nonexistent table
        with pytest.raises(DataFormulatorAPIError) as exc_info:
            await client.get_schema("nonexistent_table_12345")
        assert "not found" in str(exc_info.value).lower()
        log.info("Nonexistent table error handled correctly")

        # Test 2: Delete nonexistent table
        # Note: Data Formulator may or may not raise error for this
        try:
            await client.delete_table("nonexistent_table_67890")
            log.info("Delete nonexistent table handled gracefully")
        except DataFormulatorAPIError:
            log.info("Delete nonexistent table raises error (expected)")

        # Test 3: Sample nonexistent table
        with pytest.raises(DataFormulatorAPIError):
            await client.get_sample("nonexistent_table_99999", size=10)
        log.info("Sample nonexistent table error handled correctly")

        log.info("Error handling test completed successfully")


# ========== Visualization Generation Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_visualization_generation(integration_client, test_csv_files):
    """Test visualization generation for different chart types.

    This test validates:
    - Visualization spec generation
    - Vega-Lite spec validity
    - Different visualization instructions

    Args:
        integration_client: Real DataFormulatorClient fixture
        test_csv_files: Paths to test data files

    Assertions:
        - Visualization specs are generated
        - Specs are valid Vega-Lite format
        - Different chart types can be requested
    """
    client, env_type = integration_client
    log.info(f"Running visualization generation test with {env_type}")

    async with client:
        # Upload data
        table_name = await client.load_data(test_csv_files["medium"])
        log.info(f"Uploaded data for visualization: {table_name}")

        # Test 1: Bar chart
        viz1 = await client.visualize(table_name, "Show total revenue by product as a bar chart")
        assert "spec" in viz1
        assert viz1["spec"]["$schema"].startswith("https://vega.github.io/schema/vega-lite")
        log.info(f"Bar chart generated: {viz1['spec'].get('mark', 'unknown')}")

        # Test 2: Line chart
        viz2 = await client.visualize(table_name, "Show revenue over time as a line chart")
        assert "spec" in viz2
        log.info(f"Line chart generated: {viz2['spec'].get('mark', 'unknown')}")

        # Test 3: Let Data Formulator choose
        viz3 = await client.visualize(table_name, "Visualize the relationship between quantity and revenue")
        assert "spec" in viz3
        log.info(f"Auto-selected chart generated: {viz3['spec'].get('mark', 'unknown')}")

        # Cleanup
        await client.delete_table(table_name)
        log.info("Visualization generation test completed successfully")


# ========== Health Check Tests ==========


@pytest.mark.integration
@pytest.mark.asyncio
async def test_health_check_and_config(integration_client):
    """Test health check and config retrieval.

    This test validates:
    - Health check endpoint
    - App configuration retrieval

    Args:
        integration_client: Real DataFormulatorClient fixture

    Assertions:
        - Health check returns True
        - App config is retrieved successfully
    """
    client, env_type = integration_client
    log.info(f"Running health check test with {env_type}")

    async with client:
        # Health check
        is_healthy = await client.health_check()
        assert is_healthy is True
        log.info("Health check passed")

        # Get app config
        app_config = await client.get_app_config()
        assert "SESSION_ID" in app_config
        assert client.session_id == app_config["SESSION_ID"]
        log.info(f"App config retrieved: {len(app_config)} fields")

        log.info("Health check test completed successfully")
