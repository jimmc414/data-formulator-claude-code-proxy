"""Data Formulator HTTP Client.

This module provides an async HTTP client for interacting with the Data Formulator API.
It handles session management, request retries, and provides high-level methods for
data operations, transformations, and visualizations.

Example:
    ```python
    from src.client.data_formulator import DataFormulatorClient
    from src.utils.config import DataFormulatorConfig

    config = DataFormulatorConfig()
    async with DataFormulatorClient(config) as client:
        # Upload data
        table_name = await client.load_data("data.csv")

        # Get schema
        schema = await client.get_schema(table_name)

        # Execute transformation
        result = await client.transform(
            table_name,
            "Filter rows where col1 > 10"
        )
    ```
"""

import asyncio
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import httpx
from structlog import get_logger

from src.utils.config import DataFormulatorConfig
from src.utils.errors import (
    DataFormulatorAPIError,
    DataFormulatorError,
    TransformationError,
)

log = get_logger(__name__)


class DataFormulatorClient:
    """Async HTTP client for Data Formulator API.

    This client provides high-level methods for interacting with Data Formulator,
    including data loading, schema introspection, transformations, and visualizations.
    It manages sessions, connection pooling, and automatic retries.

    Attributes:
        config: Data Formulator configuration
        base_url: Base URL for API requests
        session_id: Current session ID (None until started)
        model_config: LLM model configuration for agent requests
    """

    def __init__(self, config: DataFormulatorConfig):
        """Initialize the Data Formulator client.

        Args:
            config: Configuration object with base_url, timeout, etc.
        """
        self.config = config
        self.base_url = config.base_url.rstrip("/")
        self.session_id: Optional[str] = None
        self._client: Optional[httpx.AsyncClient] = None
        self._is_running = False

        # Auto-configure model based on environment (Claude Code vs Anthropic API)
        self.model_config: Dict[str, str] = self._configure_model()

        log.info(
            "data_formulator_client_initialized",
            base_url=self.base_url,
            timeout=config.timeout,
            max_connections=config.max_connections,
            environment=self._get_environment_type(),
        )

    def _configure_model(self) -> Dict[str, str]:
        """Configure model based on environment auto-detection.

        Auto-detects Claude Code environment by checking if ANTHROPIC_API_KEY
        consists only of '9' characters (with optional hyphens).

        Returns:
            Model configuration dictionary
        """
        api_key = os.getenv("ANTHROPIC_API_KEY", "")

        # Claude Code detection: API key is all 9s (ignoring hyphens)
        is_claude_code = api_key and all(c == '9' for c in api_key.replace('-', ''))

        if is_claude_code:
            log.info(
                "data_formulator_environment_detected",
                environment="Claude Code",
                api_key_format="all_9s"
            )
            return {
                "endpoint": "anthropic",
                "model": "claude-sonnet-4-20250514",
                "api_key": api_key,
                "api_base": "",  # Claude Code default
                "api_version": ""
            }
        else:
            log.info(
                "data_formulator_environment_detected",
                environment="Anthropic API",
                api_key_present=bool(api_key)
            )
            return {
                "endpoint": "anthropic",
                "model": "claude-sonnet-4-20250514",
                "api_key": api_key,
                "api_base": "",  # Standard Anthropic
                "api_version": ""
            }

    def _get_environment_type(self) -> str:
        """Get the current environment type for logging.

        Returns:
            "Claude Code" or "Anthropic API"
        """
        api_key = self.model_config.get("api_key", "")
        is_claude_code = api_key and all(c == '9' for c in api_key.replace('-', ''))
        return "Claude Code" if is_claude_code else "Anthropic API"

    async def start(self) -> None:
        """Start the client and create HTTP connection pool.

        This method:
        1. Creates the httpx.AsyncClient with connection pooling
        2. Creates or retrieves a session ID from Data Formulator
        3. Marks the client as running

        Raises:
            DataFormulatorAPIError: If session creation fails
        """
        if self._is_running:
            log.warning("data_formulator_client_already_running")
            return

        # Create HTTP client with connection pooling
        limits = httpx.Limits(
            max_connections=self.config.max_connections,
            max_keepalive_connections=self.config.max_connections,
        )

        timeout = httpx.Timeout(self.config.timeout)

        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout,
            limits=limits,
            follow_redirects=True,
        )

        # Create session
        try:
            response = await self._client.post(
                "/api/get-session-id",
                json={}
            )
            response.raise_for_status()
            data = response.json()

            if data.get("status") != "ok":
                raise DataFormulatorAPIError(
                    "Failed to create session",
                    status_code=response.status_code,
                    response_data=data
                )

            self.session_id = data["session_id"]
            self._is_running = True

            log.info(
                "data_formulator_client_started",
                session_id=self.session_id,
            )

        except httpx.HTTPError as e:
            await self._client.aclose()
            self._client = None
            raise DataFormulatorAPIError(
                f"Failed to start Data Formulator client: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    async def shutdown(self) -> None:
        """Shutdown the client and close HTTP connections.

        This method:
        1. Closes the httpx client
        2. Clears the session ID
        3. Marks the client as stopped
        """
        if not self._is_running:
            log.warning("data_formulator_client_not_running")
            return

        if self._client:
            await self._client.aclose()
            self._client = None

        self._is_running = False
        session_id = self.session_id
        self.session_id = None

        log.info(
            "data_formulator_client_shutdown",
            session_id=session_id,
        )

    async def __aenter__(self) -> "DataFormulatorClient":
        """Async context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.shutdown()

    def _ensure_running(self) -> None:
        """Ensure the client is running.

        Raises:
            DataFormulatorError: If client is not running
        """
        if not self._is_running or not self._client:
            raise DataFormulatorError("Client is not running. Call start() first.")

    async def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> httpx.Response:
        """Make an HTTP request to the Data Formulator API with retry logic.

        This method implements:
        - Exponential backoff retry for network errors and 5xx codes
        - No retry for 4xx client errors
        - Configurable retry attempts from config
        - Detailed logging of retry attempts

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (without base URL)
            **kwargs: Additional arguments for httpx request

        Returns:
            HTTP response object

        Raises:
            DataFormulatorError: If client is not running
            DataFormulatorAPIError: After all retry attempts exhausted
            httpx.HTTPError: On unrecoverable errors
        """
        self._ensure_running()

        # Ensure endpoint starts with /
        if not endpoint.startswith("/"):
            endpoint = f"/{endpoint}"

        # Retry logic with exponential backoff
        max_retries = self.config.retry_attempts
        base_delay = 1.0  # Start with 1 second

        for attempt in range(max_retries + 1):
            try:
                log.debug(
                    "data_formulator_request",
                    method=method,
                    endpoint=endpoint,
                    session_id=self.session_id,
                    attempt=attempt + 1,
                    max_attempts=max_retries + 1,
                )

                response = await self._client.request(method, endpoint, **kwargs)

                log.debug(
                    "data_formulator_response",
                    method=method,
                    endpoint=endpoint,
                    status_code=response.status_code,
                    content_length=len(response.content),
                    attempt=attempt + 1,
                )

                # Check if we should retry based on status code
                if response.status_code >= 500:
                    # 5xx server errors - retry if we have attempts left
                    if attempt < max_retries:
                        delay = base_delay * (2 ** attempt)  # Exponential backoff
                        log.warning(
                            "data_formulator_server_error_retrying",
                            status_code=response.status_code,
                            attempt=attempt + 1,
                            max_attempts=max_retries + 1,
                            retry_delay=delay,
                        )
                        await asyncio.sleep(delay)
                        continue
                    else:
                        # No more retries, raise error
                        raise DataFormulatorAPIError(
                            f"Server error after {max_retries + 1} attempts: {response.status_code}",
                            status_code=response.status_code
                        )

                # Success or 4xx client error (don't retry client errors)
                return response

            except httpx.TimeoutException as e:
                # Timeout - retry if we have attempts left
                if attempt < max_retries:
                    delay = base_delay * (2 ** attempt)
                    log.warning(
                        "data_formulator_timeout_retrying",
                        attempt=attempt + 1,
                        max_attempts=max_retries + 1,
                        retry_delay=delay,
                    )
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise DataFormulatorAPIError(
                        f"Request timeout after {max_retries + 1} attempts",
                        status_code=None
                    ) from e

            except httpx.NetworkError as e:
                # Network error - retry if we have attempts left
                if attempt < max_retries:
                    delay = base_delay * (2 ** attempt)
                    log.warning(
                        "data_formulator_network_error_retrying",
                        error=str(e),
                        attempt=attempt + 1,
                        max_attempts=max_retries + 1,
                        retry_delay=delay,
                    )
                    await asyncio.sleep(delay)
                    continue
                else:
                    raise DataFormulatorAPIError(
                        f"Network error after {max_retries + 1} attempts: {e}",
                        status_code=None
                    ) from e

            except httpx.HTTPStatusError as e:
                # HTTP status error (4xx/5xx)
                # For 5xx, we retry above. For 4xx, don't retry
                if e.response.status_code >= 500 and attempt < max_retries:
                    delay = base_delay * (2 ** attempt)
                    log.warning(
                        "data_formulator_http_error_retrying",
                        status_code=e.response.status_code,
                        attempt=attempt + 1,
                        max_attempts=max_retries + 1,
                        retry_delay=delay,
                    )
                    await asyncio.sleep(delay)
                    continue
                else:
                    # 4xx error or no more retries
                    raise DataFormulatorAPIError(
                        f"HTTP error: {e}",
                        status_code=e.response.status_code
                    ) from e

        # Should never reach here, but just in case
        raise DataFormulatorAPIError(
            "Request failed after all retry attempts",
            status_code=None
        )

    async def health_check(self) -> bool:
        """Check if Data Formulator is healthy and responding.

        Returns:
            True if the server is responding, False otherwise
        """
        try:
            response = await self._request("GET", "/api/hello")
            response.raise_for_status()
            data = response.json()

            # The /api/hello endpoint returns a Vega-Lite chart spec
            # If we get a valid JSON response with a schema, consider it healthy
            return "$schema" in data and "data" in data

        except Exception as e:
            log.error(
                "data_formulator_health_check_failed",
                error=str(e),
            )
            return False

    async def get_app_config(self) -> Dict[str, Any]:
        """Get Data Formulator application configuration.

        Returns:
            Dictionary with app configuration including:
                - EXEC_PYTHON_IN_SUBPROCESS
                - DISABLE_DATABASE
                - DISABLE_FILE_UPLOAD
                - SESSION_ID

        Raises:
            DataFormulatorAPIError: If request fails
        """
        response = await self._request("GET", "/api/app-config")
        response.raise_for_status()
        return response.json()

    # ========== Data Loading Methods ==========

    async def load_data(
        self,
        file_path: Union[str, Path],
        table_name: Optional[str] = None
    ) -> str:
        """Upload a data file and create a table.

        Supports CSV, Excel (.xlsx, .xls), and JSON files.

        Args:
            file_path: Path to the data file
            table_name: Optional table name (auto-generated if not provided)

        Returns:
            The created table name (may differ from requested if renamed)

        Raises:
            DataFormulatorAPIError: If upload fails
            FileNotFoundError: If file doesn't exist
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Auto-generate table name from filename if not provided
        if table_name is None:
            table_name = file_path.stem

        log.info(
            "data_formulator_loading_data",
            file_path=str(file_path),
            table_name=table_name,
            file_size=file_path.stat().st_size,
        )

        try:
            # Prepare multipart form data
            with open(file_path, "rb") as f:
                files = {"file": (file_path.name, f, self._get_mimetype(file_path))}
                data = {"table_name": table_name}

                response = await self._request(
                    "POST",
                    "/api/tables/create-table",
                    files=files,
                    data=data
                )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise DataFormulatorAPIError(
                    f"Failed to load data: {result.get('message', 'Unknown error')}",
                    status_code=response.status_code,
                    response_data=result
                )

            created_table_name = result["table_name"]

            log.info(
                "data_formulator_data_loaded",
                requested_table_name=table_name,
                created_table_name=created_table_name,
                row_count=result.get("row_count"),
                is_renamed=result.get("is_renamed", False),
            )

            return created_table_name

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error loading data: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    def _get_mimetype(self, file_path: Path) -> str:
        """Get MIME type for file upload.

        Args:
            file_path: Path to the file

        Returns:
            MIME type string
        """
        suffix = file_path.suffix.lower()
        mimetypes = {
            ".csv": "text/csv",
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".xls": "application/vnd.ms-excel",
            ".json": "application/json",
        }
        return mimetypes.get(suffix, "application/octet-stream")

    async def load_data_from_json(
        self,
        data: List[Dict[str, Any]],
        table_name: str
    ) -> str:
        """Create a table from a list of dictionaries.

        Args:
            data: List of row dictionaries
            table_name: Name for the new table

        Returns:
            The created table name

        Raises:
            DataFormulatorAPIError: If creation fails
        """
        import json

        log.info(
            "data_formulator_loading_json_data",
            table_name=table_name,
            row_count=len(data),
        )

        try:
            # Prepare form data with raw JSON
            form_data = {
                "raw_data": json.dumps(data),
                "table_name": table_name
            }

            response = await self._request(
                "POST",
                "/api/tables/create-table",
                data=form_data
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise DataFormulatorAPIError(
                    f"Failed to load JSON data: {result.get('message', 'Unknown error')}",
                    status_code=response.status_code,
                    response_data=result
                )

            created_table_name = result["table_name"]

            log.info(
                "data_formulator_json_data_loaded",
                requested_table_name=table_name,
                created_table_name=created_table_name,
                row_count=result.get("row_count"),
            )

            return created_table_name

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error loading JSON data: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    async def list_tables(self) -> List[Dict[str, Any]]:
        """List all tables in the current session.

        Returns:
            List of table metadata dictionaries, each containing:
                - name: Table name
                - columns: List of column specs (name, type)
                - row_count: Number of rows
                - sample_rows: Sample data rows
                - view_source: SQL if it's a view, None otherwise

        Raises:
            DataFormulatorAPIError: If request fails
        """
        try:
            response = await self._request("GET", "/api/tables/list-tables")
            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise DataFormulatorAPIError(
                    f"Failed to list tables: {result.get('message', 'Unknown error')}",
                    status_code=response.status_code,
                    response_data=result
                )

            tables = result.get("tables", [])

            log.debug(
                "data_formulator_tables_listed",
                table_count=len(tables),
            )

            return tables

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error listing tables: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    async def get_schema(self, table_name: str) -> List[Dict[str, str]]:
        """Get the schema of a specific table.

        Args:
            table_name: Name of the table

        Returns:
            List of column specifications with 'name' and 'type'

        Raises:
            DataFormulatorAPIError: If table doesn't exist or request fails
        """
        # Get schema by listing tables and finding the requested table
        tables = await self.list_tables()

        for table in tables:
            if table["name"] == table_name:
                columns = table.get("columns", [])
                log.debug(
                    "data_formulator_schema_retrieved",
                    table_name=table_name,
                    column_count=len(columns),
                )
                return columns

        # Table not found
        raise DataFormulatorAPIError(
            f"Table '{table_name}' not found",
            status_code=404
        )

    async def get_sample(
        self,
        table_name: str,
        size: int = 1000,
        method: str = "random"
    ) -> List[Dict[str, Any]]:
        """Get a sample of rows from a table.

        Args:
            table_name: Name of the table to sample
            size: Number of rows to sample (default 1000)
            method: Sampling method - "random", "head", or "bottom"

        Returns:
            List of row dictionaries

        Raises:
            DataFormulatorAPIError: If request fails
        """
        if method not in ["random", "head", "bottom"]:
            raise ValueError(f"Invalid sampling method: {method}. Must be 'random', 'head', or 'bottom'")

        log.debug(
            "data_formulator_sampling_table",
            table_name=table_name,
            size=size,
            method=method,
        )

        try:
            payload = {
                "table": table_name,
                "size": size,
                "method": method
            }

            response = await self._request(
                "POST",
                "/api/tables/sample-table",
                json=payload
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise DataFormulatorAPIError(
                    f"Failed to sample table: {result.get('message', 'Unknown error')}",
                    status_code=response.status_code,
                    response_data=result
                )

            rows = result.get("rows", [])

            log.debug(
                "data_formulator_table_sampled",
                table_name=table_name,
                rows_returned=len(rows),
                total_row_count=result.get("total_row_count"),
            )

            return rows

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error sampling table: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    async def delete_table(self, table_name: str) -> None:
        """Delete a table from the session.

        Args:
            table_name: Name of the table to delete

        Raises:
            DataFormulatorAPIError: If deletion fails
        """
        log.info(
            "data_formulator_deleting_table",
            table_name=table_name,
        )

        try:
            payload = {"table_name": table_name}

            response = await self._request(
                "POST",
                "/api/tables/delete-table",
                json=payload
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise DataFormulatorAPIError(
                    f"Failed to delete table: {result.get('message', 'Unknown error')}",
                    status_code=response.status_code,
                    response_data=result
                )

            log.info(
                "data_formulator_table_deleted",
                table_name=table_name,
            )

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error deleting table: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    # ========== Transformation Methods ==========

    async def transform(
        self,
        table_name: str,
        instruction: str,
        chart_type: Optional[str] = None,
        chart_encodings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute a data transformation with optional visualization.

        Args:
            table_name: Name of the input table
            instruction: Natural language transformation instruction
            chart_type: Optional chart type (bar, line, scatter, etc.)
            chart_encodings: Optional Vega-Lite encoding specification

        Returns:
            Transformation result containing:
                - status: "ok" or "error"
                - data: Transformed data rows
                - code: Python/SQL transformation code
                - spec: Vega-Lite visualization spec (if chart requested)
                - dialog: Conversation history

        Raises:
            TransformationError: If transformation execution fails
            DataFormulatorAPIError: If API request fails
        """
        import uuid

        log.info(
            "data_formulator_transform_request",
            table_name=table_name,
            instruction=instruction[:100],  # Truncate for logging
            chart_type=chart_type,
        )

        try:
            # Get table data for the transformation
            sample = await self.get_sample(table_name, size=1000)

            # Prepare input tables format expected by Data Formulator
            input_tables = [
                {
                    "name": table_name,
                    "rows": sample
                }
            ]

            # Prepare chart encodings (empty dict for recommendation mode)
            encodings = chart_encodings if chart_encodings is not None else {}

            # Build request payload
            payload = {
                "token": str(uuid.uuid4()),
                "model": self.model_config,
                "input_tables": input_tables,
                "extra_prompt": instruction,
                "chart_type": chart_type or "",
                "chart_encodings": encodings,
                "language": "python",  # Default to Python
                "max_repair_attempts": self.config.retry_attempts,
                "agent_coding_rules": "",
                "additional_messages": []
            }

            response = await self._request(
                "POST",
                "/api/agent/derive-data",
                json=payload
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "ok":
                raise DataFormulatorAPIError(
                    f"Transform request failed: {result}",
                    status_code=response.status_code,
                    response_data=result
                )

            # Extract first result
            results = result.get("results", [])
            if not results:
                raise TransformationError("No transformation results returned")

            transformation_result = results[0]

            if transformation_result.get("status") == "error":
                error_msg = transformation_result.get("content", "Unknown transformation error")
                raise TransformationError(f"Transformation failed: {error_msg}")

            log.info(
                "data_formulator_transform_success",
                table_name=table_name,
                result_rows=len(transformation_result.get("data", [])),
                has_visualization=("spec" in transformation_result),
            )

            return transformation_result

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error during transformation: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    async def refine(
        self,
        dialog: List[Dict[str, str]],
        new_instruction: str,
        table_name: str,
        latest_data: List[Dict[str, Any]],
        chart_type: Optional[str] = None,
        chart_encodings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Refine a previous transformation with a new instruction.

        Args:
            dialog: Conversation history from previous transformation
            new_instruction: New transformation instruction
            table_name: Original table name
            latest_data: Current data state
            chart_type: Optional chart type
            chart_encodings: Optional Vega-Lite encoding specification

        Returns:
            Refinement result (same format as transform())

        Raises:
            TransformationError: If refinement execution fails
            DataFormulatorAPIError: If API request fails
        """
        import uuid

        log.info(
            "data_formulator_refine_request",
            table_name=table_name,
            new_instruction=new_instruction[:100],  # Truncate for logging
            dialog_length=len(dialog),
        )

        try:
            # Get original table sample
            sample = await self.get_sample(table_name, size=1000)

            # Prepare input tables
            input_tables = [
                {
                    "name": table_name,
                    "rows": sample
                }
            ]

            # Prepare chart encodings
            encodings = chart_encodings if chart_encodings is not None else {}

            # Build request payload for refinement
            payload = {
                "token": str(uuid.uuid4()),
                "model": self.model_config,
                "input_tables": input_tables,
                "dialog": dialog,
                "chart_type": chart_type or "",
                "chart_encodings": encodings,
                "new_instruction": new_instruction,
                "latest_data_sample": latest_data,
                "max_repair_attempts": self.config.retry_attempts,
                "agent_coding_rules": "",
                "language": "python"
            }

            response = await self._request(
                "POST",
                "/api/agent/refine-data",
                json=payload
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "ok":
                raise DataFormulatorAPIError(
                    f"Refine request failed: {result}",
                    status_code=response.status_code,
                    response_data=result
                )

            # Extract first result
            results = result.get("results", [])
            if not results:
                raise TransformationError("No refinement results returned")

            refinement_result = results[0]

            if refinement_result.get("status") == "error":
                error_msg = refinement_result.get("content", "Unknown refinement error")
                raise TransformationError(f"Refinement failed: {error_msg}")

            log.info(
                "data_formulator_refine_success",
                table_name=table_name,
                result_rows=len(refinement_result.get("data", [])),
            )

            return refinement_result

        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(
                f"HTTP error during refinement: {e}",
                status_code=getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            ) from e

    # ========== Visualization Methods ==========

    async def visualize(
        self,
        table_name: str,
        instruction: str
    ) -> Dict[str, Any]:
        """Generate a visualization for a table based on natural language instruction.

        This is a convenience wrapper around transform() that focuses on visualization.
        It uses Data Formulator's recommendation mode (empty chart_encodings) to let
        the LLM suggest the best visualization for the data and instruction.

        Args:
            table_name: Name of the table to visualize
            instruction: Natural language visualization instruction
                Example: "Show the relationship between price and sales"
                Example: "Create a bar chart of monthly revenue"

        Returns:
            Visualization result containing:
                - spec: Vega-Lite visualization specification
                - data: Data used for the visualization
                - code: Python code that generated the visualization
                - dialog: Conversation history

        Raises:
            DataFormulatorAPIError: If visualization fails
        """
        log.info(
            "data_formulator_visualize_request",
            table_name=table_name,
            instruction=instruction[:100],
        )

        # Call transform with empty encodings to trigger recommendation mode
        # In recommendation mode, Data Formulator will suggest the best visualization
        result = await self.transform(
            table_name=table_name,
            instruction=instruction,
            chart_type="",  # Let Data Formulator choose
            chart_encodings={}  # Empty dict triggers recommendation mode
        )

        # Verify we got a visualization spec
        if "spec" not in result:
            log.warning(
                "data_formulator_no_visualization_returned",
                table_name=table_name,
            )

        return result

    # ========== Thread Management Methods ==========

    async def create_branch(
        self,
        dialog: List[Dict[str, str]]
    ) -> str:
        """Create a new conversation branch from existing dialog.

        This allows exploring alternative transformation paths from a given point
        in the conversation. Since Data Formulator manages conversation state through
        dialog history, branching is a client-side operation that copies the dialog.

        Args:
            dialog: Existing conversation history to branch from

        Returns:
            Branch identifier (UUID for client-side tracking)

        Example:
            ```python
            # Initial transformation
            result1 = await client.transform(table, "Filter col1 > 10")
            dialog = result1["dialog"]

            # Create a branch to explore alternative path
            branch_id = await client.create_branch(dialog)

            # Continue with refinement from the branch point
            result2 = await client.refine(dialog, "Filter col1 > 20", table, result1["data"])
            ```
        """
        import uuid

        # Generate a unique branch ID for client-side tracking
        branch_id = str(uuid.uuid4())

        log.info(
            "data_formulator_branch_created",
            branch_id=branch_id,
            dialog_length=len(dialog),
        )

        # In Data Formulator, branching is implicit through dialog management
        # The client can maintain multiple dialog histories to represent branches
        # This method serves as a marker/utility for tracking branches client-side

        return branch_id

    async def get_history(self) -> List[Dict[str, Any]]:
        """Get transformation history for the current session.

        Note: Data Formulator does not persist transformation history server-side
        beyond the current session's database tables. This method lists all tables
        in the session, which represents the transformation history indirectly.

        For full transformation history including code and dialog, clients should
        maintain their own history of transformation results client-side.

        Returns:
            List of table metadata representing transformation outputs

        Example:
            ```python
            # Get all tables created during transformations
            history = await client.get_history()

            for item in history:
                print(f"Table: {item['name']}")
                print(f"Rows: {item['row_count']}")
                print(f"Columns: {[c['name'] for c in item['columns']]}")
            ```
        """
        log.debug("data_formulator_getting_history")

        # Return list of tables as a proxy for transformation history
        # Each table represents the output of a transformation
        tables = await self.list_tables()

        log.info(
            "data_formulator_history_retrieved",
            table_count=len(tables),
        )

        return tables

    # ========== Utility Methods ==========

    @property
    def is_running(self) -> bool:
        """Check if the client is currently running."""
        return self._is_running

    def get_session_id(self) -> Optional[str]:
        """Get the current session ID.

        Returns:
            Session ID if client is running, None otherwise
        """
        return self.session_id
