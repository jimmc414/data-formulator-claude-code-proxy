"""Unit tests for DataFormulatorClient.

These tests use mocked httpx responses to test the client without requiring
a running Data Formulator server.
"""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch, mock_open
import pytest
import httpx

from src.client.data_formulator import DataFormulatorClient
from src.utils.config import DataFormulatorConfig
from src.utils.errors import DataFormulatorAPIError, DataFormulatorError, TransformationError


# ========== Fixtures ==========

def create_mock_response(status_code: int, json_data: dict) -> Mock:
    """Create a mock httpx.Response with all required attributes."""
    response = Mock(spec=httpx.Response)
    response.status_code = status_code
    response.json.return_value = json_data
    response.raise_for_status = Mock()
    response.content = str(json_data).encode('utf-8')
    return response


@pytest.fixture
def df_config():
    """Provide Data Formulator configuration for testing."""
    return DataFormulatorConfig(
        base_url="http://localhost:5000",
        timeout=30,
        max_connections=5,
        retry_attempts=3
    )


@pytest.fixture
def mock_httpx_client():
    """Provide a mocked httpx.AsyncClient."""
    client = AsyncMock(spec=httpx.AsyncClient)

    # Mock common responses
    client.request = AsyncMock()
    client.aclose = AsyncMock()

    return client


@pytest.fixture
async def df_client(df_config, mock_httpx_client):
    """Provide a DataFormulatorClient with mocked httpx client."""
    client = DataFormulatorClient(df_config)

    # Mock the session creation response
    session_response = Mock(spec=httpx.Response)
    session_response.status_code = 200
    session_response.json.return_value = {
        "status": "ok",
        "session_id": "test-session-123"
    }
    session_response.raise_for_status = Mock()

    with patch('httpx.AsyncClient', return_value=mock_httpx_client):
        mock_httpx_client.post.return_value = session_response
        mock_httpx_client.request.return_value = session_response

        await client.start()

        yield client

        await client.shutdown()


# ========== Initialization Tests ==========

def test_client_initialization(df_config):
    """Test client initializes with correct configuration."""
    client = DataFormulatorClient(df_config)

    assert client.config == df_config
    assert client.base_url == "http://localhost:5000"
    assert client.session_id is None
    assert client._client is None
    assert client._is_running is False


def test_client_initialization_strips_trailing_slash():
    """Test base URL trailing slash is stripped."""
    config = DataFormulatorConfig(base_url="http://localhost:5000/")
    client = DataFormulatorClient(config)

    assert client.base_url == "http://localhost:5000"


# ========== Lifecycle Tests ==========

async def test_start_creates_session(df_config):
    """Test start() creates httpx client and session."""
    client = DataFormulatorClient(df_config)

    session_response = Mock(spec=httpx.Response)
    session_response.status_code = 200
    session_response.json.return_value = {
        "status": "ok",
        "session_id": "new-session-456"
    }
    session_response.raise_for_status = Mock()

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = session_response

    with patch('httpx.AsyncClient', return_value=mock_client):
        await client.start()

    assert client.is_running is True
    assert client.session_id == "new-session-456"
    assert client._client is not None


async def test_start_handles_session_creation_failure(df_config):
    """Test start() raises error if session creation fails."""
    client = DataFormulatorClient(df_config)

    session_response = Mock(spec=httpx.Response)
    session_response.status_code = 500
    session_response.json.return_value = {"status": "error"}
    session_response.raise_for_status = Mock()
    session_response.content = b'{"status": "error"}'

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = session_response
    mock_client.request.return_value = session_response
    mock_client.aclose = AsyncMock()

    with patch('httpx.AsyncClient', return_value=mock_client):
        with pytest.raises(DataFormulatorAPIError, match="Failed to create session"):
            await client.start()

    # Client cleanup happens after error
    assert client.is_running is False


async def test_start_when_already_running(df_client):
    """Test start() does nothing if already running."""
    # Client is already started via fixture
    assert df_client.is_running is True
    initial_session_id = df_client.session_id

    # Try to start again
    await df_client.start()

    # Should be unchanged
    assert df_client.session_id == initial_session_id


async def test_shutdown_closes_client(df_client):
    """Test shutdown() closes httpx client and clears state."""
    assert df_client.is_running is True
    session_id = df_client.session_id

    await df_client.shutdown()

    assert df_client.is_running is False
    assert df_client.session_id is None
    assert df_client._client is None


async def test_shutdown_when_not_running(df_config):
    """Test shutdown() does nothing if not running."""
    client = DataFormulatorClient(df_config)

    # Should not raise error
    await client.shutdown()

    assert client.is_running is False


async def test_context_manager(df_config):
    """Test async context manager starts and shuts down client."""
    session_response = Mock(spec=httpx.Response)
    session_response.status_code = 200
    session_response.json.return_value = {
        "status": "ok",
        "session_id": "context-session"
    }
    session_response.raise_for_status = Mock()

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = session_response
    mock_client.request.return_value = session_response

    with patch('httpx.AsyncClient', return_value=mock_client):
        async with DataFormulatorClient(df_config) as client:
            assert client.is_running is True
            assert client.session_id == "context-session"

        # After context exit, should be shut down
        assert client.is_running is False


# ========== Request Method Tests ==========

async def test_request_ensures_client_running(df_config):
    """Test _request() raises error if client not started."""
    client = DataFormulatorClient(df_config)

    with pytest.raises(DataFormulatorError, match="Client is not running"):
        await client._request("GET", "/api/hello")


async def test_request_adds_leading_slash(df_client, mock_httpx_client):
    """Test _request() adds leading slash to endpoint."""
    response = Mock(spec=httpx.Response)
    response.status_code = 200
    response.content = b"{}"
    mock_httpx_client.request.return_value = response

    await df_client._request("GET", "api/hello")

    # Should have added leading slash
    mock_httpx_client.request.assert_called_once()
    args, kwargs = mock_httpx_client.request.call_args
    assert args[1] == "/api/hello"


async def test_request_retry_on_500_error(df_client, mock_httpx_client):
    """Test _request() retries on 5xx server errors."""
    # First two attempts return 500, third succeeds
    error_response = Mock(spec=httpx.Response)
    error_response.status_code = 500
    error_response.content = b"Server error"

    success_response = Mock(spec=httpx.Response)
    success_response.status_code = 200
    success_response.content = b"{}"

    mock_httpx_client.request.side_effect = [
        error_response,
        error_response,
        success_response
    ]

    response = await df_client._request("GET", "/api/hello")

    assert response.status_code == 200
    assert mock_httpx_client.request.call_count == 3


async def test_request_no_retry_on_400_error(df_client, mock_httpx_client):
    """Test _request() does not retry on 4xx client errors."""
    error_response = Mock(spec=httpx.Response)
    error_response.status_code = 404
    error_response.content = b"Not found"

    mock_httpx_client.request.return_value = error_response

    response = await df_client._request("GET", "/api/missing")

    assert response.status_code == 404
    assert mock_httpx_client.request.call_count == 1


async def test_request_retry_on_timeout(df_client, mock_httpx_client):
    """Test _request() retries on timeout errors."""
    success_response = Mock(spec=httpx.Response)
    success_response.status_code = 200
    success_response.content = b"{}"

    mock_httpx_client.request.side_effect = [
        httpx.TimeoutException("Timeout"),
        success_response
    ]

    response = await df_client._request("GET", "/api/hello")

    assert response.status_code == 200
    assert mock_httpx_client.request.call_count == 2


async def test_request_exhausts_retries(df_client, mock_httpx_client):
    """Test _request() raises error after exhausting retries."""
    error_response = Mock(spec=httpx.Response)
    error_response.status_code = 500
    error_response.content = b"Server error"

    # All attempts fail (3 retries + 1 initial = 4 total)
    mock_httpx_client.request.return_value = error_response

    with pytest.raises(DataFormulatorAPIError, match="Server error after 4 attempts"):
        await df_client._request("GET", "/api/hello")

    assert mock_httpx_client.request.call_count == 4


# ========== Health Check Tests ==========

async def test_health_check_success(df_client, mock_httpx_client):
    """Test health_check() returns True when server responds."""
    response = Mock(spec=httpx.Response)
    response.status_code = 200
    response.json.return_value = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": []}
    }
    response.raise_for_status = Mock()
    response.content = b'{"$schema": "...", "data": {}}'

    mock_httpx_client.request.return_value = response

    result = await df_client.health_check()

    assert result is True


async def test_health_check_failure(df_client, mock_httpx_client):
    """Test health_check() returns False on error."""
    mock_httpx_client.request.side_effect = httpx.NetworkError("Connection failed")

    result = await df_client.health_check()

    assert result is False


# ========== Data Loading Tests ==========

async def test_load_data_from_csv(df_client, mock_httpx_client):
    """Test load_data() uploads CSV file successfully."""
    response = create_mock_response(200, {
        "status": "success",
        "table_name": "my_table",
        "row_count": 100,
        "columns": ["col1", "col2"],
        "is_renamed": False
    })

    mock_httpx_client.request.return_value = response

    # Create a temporary CSV file
    with patch('builtins.open', mock_open(read_data=b"col1,col2\n1,2\n3,4")):
        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.stat') as mock_stat:
                mock_stat.return_value.st_size = 100

                table_name = await df_client.load_data("/tmp/test.csv", "my_table")

    assert table_name == "my_table"


async def test_load_data_file_not_found(df_client):
    """Test load_data() raises FileNotFoundError for missing file."""
    with pytest.raises(FileNotFoundError, match="File not found"):
        await df_client.load_data("/nonexistent/file.csv")


async def test_load_data_auto_table_name(df_client, mock_httpx_client):
    """Test load_data() auto-generates table name from filename."""
    response = create_mock_response(200, {
        "status": "success",
        "table_name": "sales_data",
        "row_count": 50,
        "columns": ["month", "revenue"],
        "is_renamed": False
    })

    mock_httpx_client.request.return_value = response

    with patch('builtins.open', mock_open(read_data=b"month,revenue")):
        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.stat') as mock_stat:
                mock_stat.return_value.st_size = 50

                table_name = await df_client.load_data("/data/sales_data.csv")

    assert table_name == "sales_data"


async def test_load_data_from_json(df_client, mock_httpx_client):
    """Test load_data_from_json() creates table from JSON data."""
    response = create_mock_response(200, {
        "status": "success",
        "table_name": "json_table",
        "row_count": 3,
        "columns": ["id", "name"]
    })

    mock_httpx_client.request.return_value = response

    data = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
        {"id": 3, "name": "Charlie"}
    ]

    table_name = await df_client.load_data_from_json(data, "json_table")

    assert table_name == "json_table"


async def test_list_tables(df_client, mock_httpx_client):
    """Test list_tables() returns table metadata."""
    response = create_mock_response(200, {
        "status": "success",
        "tables": [
            {
                "name": "table1",
                "columns": [{"name": "col1", "type": "INTEGER"}],
                "row_count": 100,
                "sample_rows": [],
                "view_source": None
            },
            {
                "name": "table2",
                "columns": [{"name": "col2", "type": "VARCHAR"}],
                "row_count": 50,
                "sample_rows": [],
                "view_source": None
            }
        ]
    })

    mock_httpx_client.request.return_value = response

    tables = await df_client.list_tables()

    assert len(tables) == 2
    assert tables[0]["name"] == "table1"
    assert tables[1]["name"] == "table2"


async def test_get_schema(df_client, mock_httpx_client):
    """Test get_schema() returns column specifications."""
    # Mock list_tables response
    response = create_mock_response(200, {
        "status": "success",
        "tables": [
            {
                "name": "my_table",
                "columns": [
                    {"name": "id", "type": "INTEGER"},
                    {"name": "name", "type": "VARCHAR"}
                ],
                "row_count": 10,
                "sample_rows": [],
                "view_source": None
            }
        ]
    })

    mock_httpx_client.request.return_value = response

    schema = await df_client.get_schema("my_table")

    assert len(schema) == 2
    assert schema[0]["name"] == "id"
    assert schema[0]["type"] == "INTEGER"


async def test_get_schema_table_not_found(df_client, mock_httpx_client):
    """Test get_schema() raises error for nonexistent table."""
    response = create_mock_response(200, {
        "status": "success",
        "tables": []
    })

    mock_httpx_client.request.return_value = response

    with pytest.raises(DataFormulatorAPIError, match="Table 'missing' not found"):
        await df_client.get_schema("missing")


async def test_get_sample(df_client, mock_httpx_client):
    """Test get_sample() returns sample rows."""
    response = create_mock_response(200, {
        "status": "success",
        "rows": [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"}
        ],
        "total_row_count": 100
    })

    mock_httpx_client.request.return_value = response

    rows = await df_client.get_sample("my_table", size=2, method="random")

    assert len(rows) == 2
    assert rows[0]["id"] == 1


async def test_get_sample_invalid_method(df_client):
    """Test get_sample() raises error for invalid sampling method."""
    with pytest.raises(ValueError, match="Invalid sampling method"):
        await df_client.get_sample("my_table", method="invalid")


async def test_delete_table(df_client, mock_httpx_client):
    """Test delete_table() removes table successfully."""
    response = create_mock_response(200, {
        "status": "success",
        "message": "Table my_table dropped"
    })

    mock_httpx_client.request.return_value = response

    # Should not raise error
    await df_client.delete_table("my_table")


# ========== Transformation Tests ==========

async def test_transform_success(df_client, mock_httpx_client):
    """Test transform() executes transformation successfully."""
    # Mock get_sample response
    sample_response = create_mock_response(200, {
        "status": "success",
        "rows": [{"col1": 1}, {"col1": 2}],
        "total_row_count": 2
    })

    # Mock transform response
    transform_response = create_mock_response(200, {
        "status": "ok",
        "results": [
            {
                "status": "ok",
                "data": [{"col1": 2}],
                "code": "df[df['col1'] > 1]",
                "dialog": [],
                "spec": {"$schema": "...", "data": {}}
            }
        ]
    })

    mock_httpx_client.request.side_effect = [sample_response, transform_response]

    result = await df_client.transform("my_table", "Filter col1 > 1")

    assert result["status"] == "ok"
    assert len(result["data"]) == 1
    assert "code" in result


async def test_transform_execution_error(df_client, mock_httpx_client):
    """Test transform() raises TransformationError on execution failure."""
    # Mock get_sample response
    sample_response = create_mock_response(200, {
        "status": "success",
        "rows": [{"col1": 1}],
        "total_row_count": 1
    })

    # Mock transform response with error
    transform_response = create_mock_response(200, {
        "status": "ok",
        "results": [
            {
                "status": "error",
                "content": "NameError: name 'df' is not defined"
            }
        ]
    })

    mock_httpx_client.request.side_effect = [sample_response, transform_response]

    with pytest.raises(TransformationError, match="Transformation failed"):
        await df_client.transform("my_table", "Invalid instruction")


async def test_refine_success(df_client, mock_httpx_client):
    """Test refine() executes refinement successfully."""
    # Mock get_sample response
    sample_response = create_mock_response(200, {
        "status": "success",
        "rows": [{"col1": 1}],
        "total_row_count": 1
    })

    # Mock refine response
    refine_response = create_mock_response(200, {
        "status": "ok",
        "results": [
            {
                "status": "ok",
                "data": [{"col1": 3}],
                "code": "df[df['col1'] > 2]",
                "dialog": []
            }
        ]
    })

    mock_httpx_client.request.side_effect = [sample_response, refine_response]

    dialog = [{"role": "user", "content": "Filter col1 > 1"}]
    latest_data = [{"col1": 2}]

    result = await df_client.refine(dialog, "Filter col1 > 2", "my_table", latest_data)

    assert result["status"] == "ok"
    assert len(result["data"]) == 1


# ========== Visualization Tests ==========

async def test_visualize(df_client, mock_httpx_client):
    """Test visualize() generates visualization successfully."""
    # Mock get_sample response
    sample_response = create_mock_response(200, {
        "status": "success",
        "rows": [{"month": "Jan", "sales": 100}],
        "total_row_count": 1
    })

    # Mock visualize response
    viz_response = create_mock_response(200, {
        "status": "ok",
        "results": [
            {
                "status": "ok",
                "data": [{"month": "Jan", "sales": 100}],
                "code": "...",
                "spec": {
                    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                    "mark": "bar",
                    "encoding": {}
                },
                "dialog": []
            }
        ]
    })

    mock_httpx_client.request.side_effect = [sample_response, viz_response]

    result = await df_client.visualize("sales_data", "Show monthly sales")

    assert "spec" in result
    assert result["spec"]["mark"] == "bar"


# ========== Thread Management Tests ==========

async def test_create_branch(df_client):
    """Test create_branch() generates branch ID."""
    dialog = [{"role": "user", "content": "Test"}]

    branch_id = await df_client.create_branch(dialog)

    assert isinstance(branch_id, str)
    assert len(branch_id) == 36  # UUID format


async def test_get_history(df_client, mock_httpx_client):
    """Test get_history() returns transformation history."""
    response = create_mock_response(200, {
        "status": "success",
        "tables": [
            {"name": "result1", "row_count": 10},
            {"name": "result2", "row_count": 20}
        ]
    })

    mock_httpx_client.request.return_value = response

    history = await df_client.get_history()

    assert len(history) == 2
    assert history[0]["name"] == "result1"


# ========== Utility Method Tests ==========

def test_is_running_property(df_config):
    """Test is_running property reflects client state."""
    client = DataFormulatorClient(df_config)

    assert client.is_running is False

    client._is_running = True
    assert client.is_running is True


def test_get_session_id(df_config):
    """Test get_session_id() returns session ID."""
    client = DataFormulatorClient(df_config)

    assert client.get_session_id() is None

    client.session_id = "test-123"
    assert client.get_session_id() == "test-123"


def test_get_mimetype(df_config):
    """Test _get_mimetype() returns correct MIME types."""
    client = DataFormulatorClient(df_config)

    assert client._get_mimetype(Path("data.csv")) == "text/csv"
    assert client._get_mimetype(Path("data.xlsx")) == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert client._get_mimetype(Path("data.xls")) == "application/vnd.ms-excel"
    assert client._get_mimetype(Path("data.json")) == "application/json"
    assert client._get_mimetype(Path("data.unknown")) == "application/octet-stream"
