# Data Formulator API Reference

**Generated**: 2025-11-15
**Phase**: 3 - Data Formulator HTTP Client
**Base URL**: `http://localhost:5000`

---

## Overview

Data Formulator provides a Flask-based REST API for data transformation and visualization. The API is organized into three main groups:

1. **Core App Routes** (`/api/*`) - Configuration, health checks, session management
2. **Agent Routes** (`/api/agent/*`) - LLM-powered transformations, visualizations, data operations
3. **Table Routes** (`/api/tables/*`) - Database operations, data loading, table management

---

## Authentication & Session Management

### Session Lifecycle

Data Formulator uses Flask sessions (cookies) for state management when database is enabled.

#### Create/Get Session ID

```http
POST /api/get-session-id
Content-Type: application/json

{
  "session_id": "optional-existing-session-id"
}
```

**Response**:
```json
{
  "status": "ok",
  "session_id": "a5985f3a969059d01f717a18e6802759"
}
```

**Notes**:
- If `session_id` is not provided, a new one is generated
- Session ID should be included in subsequent requests via cookies or request body
- Session IDs are hex-encoded (32 characters)

---

## Core App Routes

### Health Check

Simple endpoint to verify the server is running.

```http
GET /api/hello
```

**Response**:
```json
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "description": "A simple bar chart with embedded data.",
  "data": { "values": [...] },
  "mark": "bar",
  "encoding": {...}
}
```

**Use Case**: Health checks, server availability testing

### Get App Configuration

```http
GET /api/app-config
```

**Response**:
```json
{
  "EXEC_PYTHON_IN_SUBPROCESS": false,
  "DISABLE_DISPLAY_KEYS": false,
  "DISABLE_DATABASE": false,
  "DISABLE_FILE_UPLOAD": false,
  "PROJECT_FRONT_PAGE": false,
  "SESSION_ID": "session-id-or-null"
}
```

### Get Example Datasets

```http
GET /api/example-datasets
```

**Response**: List of example datasets available for loading

---

## Table Routes (`/api/tables/*`)

### List Tables

Get all tables in the current session's database.

```http
GET /api/tables/list-tables
```

**Response**:
```json
{
  "status": "success",
  "tables": [
    {
      "name": "table_name",
      "columns": [
        {"name": "col1", "type": "INTEGER"},
        {"name": "col2", "type": "VARCHAR"}
      ],
      "row_count": 1000,
      "sample_rows": [{...}, {...}],
      "view_source": null
    }
  ]
}
```

**Error Response** (401/500):
```json
{
  "status": "error",
  "message": "session_id not found, please refresh the page"
}
```

### Create Table (Upload Data)

Upload CSV, Excel, or JSON files to create a new table.

```http
POST /api/tables/create-table
Content-Type: multipart/form-data

file: <binary-data>
table_name: "my_data"
```

**Alternative** (Raw JSON data):
```http
POST /api/tables/create-table
Content-Type: multipart/form-data

raw_data: '[{"col1": 1, "col2": "a"}, {"col1": 2, "col2": "b"}]'
table_name: "my_data"
```

**Success Response**:
```json
{
  "status": "success",
  "table_name": "my_data",
  "row_count": 100,
  "columns": ["col1", "col2"],
  "original_name": "my_data",
  "is_renamed": false
}
```

**Error Codes**:
- `400` - No file/data provided, invalid file format
- `500` - Database error

**Notes**:
- Supported formats: `.csv`, `.xlsx`, `.xls`, `.json`
- Table names are sanitized (lowercase, underscores, alphanumeric)
- Duplicate names get auto-incremented suffix: `table_1`, `table_2`
- Maximum file size: determined by Flask config

### Get Table Data

Retrieve paginated table data.

```http
GET /api/tables/get-table?table_name=my_data&page=1&page_size=100
```

**Response**:
```json
{
  "status": "success",
  "table_name": "my_data",
  "columns": ["col1", "col2"],
  "rows": [{...}, {...}],
  "total_rows": 1000,
  "page": 1,
  "page_size": 100
}
```

**Query Parameters**:
- `table_name` (required): Name of the table
- `page` (optional, default=1): Page number
- `page_size` (optional, default=100): Rows per page

### Sample Table

Get a sample of table data with optional filtering and aggregation.

```http
POST /api/tables/sample-table
Content-Type: application/json

{
  "table": "my_data",
  "size": 1000,
  "method": "random",
  "aggregate_fields_and_functions": [["col1", "sum"], ["col2", "avg"]],
  "select_fields": ["col3", "col4"],
  "order_by_fields": ["col3"]
}
```

**Request Fields**:
- `table` (required): Table name
- `size` (optional, default=1000): Number of rows to sample
- `method` (optional, default="random"): Sampling method - `"random"`, `"head"`, `"bottom"`
- `aggregate_fields_and_functions` (optional): Array of `[field, function]` tuples for aggregation
  - Supported functions: `count`, `sum`, `avg`/`average`/`mean`, `min`, `max`
  - Use `[null, "count"]` for COUNT(*)
- `select_fields` (optional): Fields to group by (used with aggregation)
- `order_by_fields` (optional): Fields to order results

**Response**:
```json
{
  "status": "success",
  "rows": [{...}, {...}],
  "total_row_count": 5000
}
```

### Delete Table

```http
POST /api/tables/delete-table
Content-Type: application/json

{
  "table_name": "my_data"
}
```

**Response**:
```json
{
  "status": "success",
  "message": "Table/view my_data dropped"
}
```

### Analyze Table

Get statistical summary of a table.

```http
POST /api/tables/analyze
Content-Type: application/json

{
  "table_name": "my_data"
}
```

**Response**:
```json
{
  "status": "success",
  "table_name": "my_data",
  "statistics": [
    {
      "column": "col1",
      "type": "INTEGER",
      "statistics": {
        "count": 1000,
        "unique_count": 500,
        "null_count": 10,
        "min": 1,
        "max": 999,
        "avg": 500.5
      }
    }
  ]
}
```

**Notes**:
- Numeric columns (INTEGER, DOUBLE, DECIMAL) include min/max/avg
- All columns include count, unique_count, null_count

---

## Agent Routes (`/api/agent/*`)

All agent endpoints require a `model` configuration object specifying the LLM to use.

### Model Configuration Format

```json
{
  "endpoint": "anthropic",
  "model": "claude-sonnet-4-20250514",
  "api_key": "your-api-key",
  "api_base": "",
  "api_version": ""
}
```

**Supported Endpoints**: `anthropic`, `openai`, `azure`, `gemini`, `ollama`

### Check Available Models

List and test all configured models.

```http
GET /api/agent/check-available-models
```

**Response**:
```json
[
  {
    "id": "anthropic-claude-sonnet-4-20250514-***-***-***",
    "endpoint": "anthropic",
    "model": "claude-sonnet-4-20250514",
    "api_key": "***",
    "api_base": "",
    "api_version": ""
  }
]
```

### Test Model

Verify a specific model configuration.

```http
POST /api/agent/test-model
Content-Type: application/json

{
  "model": {
    "endpoint": "anthropic",
    "model": "claude-sonnet-4-20250514",
    "api_key": "your-key",
    "api_base": "",
    "api_version": ""
  }
}
```

**Response** (Success):
```json
{
  "model": {...},
  "status": "ok",
  "message": ""
}
```

**Response** (Error):
```json
{
  "model": {...},
  "status": "error",
  "message": "Connection timeout or API error details"
}
```

### Derive Data (Transformations)

Execute data transformations and generate visualizations.

```http
POST /api/agent/derive-data
Content-Type: application/json

{
  "token": "unique-request-id",
  "model": {...},
  "input_tables": [
    {
      "name": "table1",
      "rows": [{...}, {...}]
    }
  ],
  "extra_prompt": "Filter rows where col1 > 10",
  "chart_type": "bar",
  "chart_encodings": {
    "x": {"field": "col1", "type": "nominal"},
    "y": {"field": "col2", "type": "quantitative"}
  },
  "language": "python",
  "max_repair_attempts": 1,
  "agent_coding_rules": "",
  "additional_messages": []
}
```

**Request Fields**:
- `token` (required): Client-generated request identifier
- `model` (required): Model configuration object
- `input_tables` (required): Array of table objects with `name` and `rows`
- `extra_prompt` (required): Natural language transformation instruction
- `chart_type` (optional): Chart type for visualization - `"bar"`, `"line"`, `"scatter"`, etc.
- `chart_encodings` (optional): Vega-Lite encoding specification
  - If empty `{}`, enters "recommendation" mode (suggests visualizations)
  - If provided, enters "transform" mode (executes specific transformation)
- `language` (optional, default="python"): Execution language - `"python"` or `"sql"`
- `max_repair_attempts` (optional, default=1): Number of retries on errors
- `agent_coding_rules` (optional): Custom coding guidelines for the agent
- `additional_messages` (optional): Previous conversation context

**Response**:
```json
{
  "token": "unique-request-id",
  "status": "ok",
  "results": [
    {
      "status": "ok",
      "content": "output-table-name",
      "data": [{...}, {...}],
      "code": "# Python transformation code\nimport pandas as pd\n...",
      "dialog": [
        {"role": "system", "content": "..."},
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
      ],
      "spec": {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": [...]},
        "mark": "bar",
        "encoding": {...}
      }
    }
  ]
}
```

**Error Response**:
```json
{
  "status": "ok",
  "results": [
    {
      "status": "error",
      "content": "Traceback of execution error",
      "dialog": [...]
    }
  ]
}
```

**Notes**:
- Transformation mode: Executes specific transformations with chart encodings
- Recommendation mode: Suggests best visualizations when `chart_encodings` is empty
- Agent attempts auto-repair up to `max_repair_attempts` times on errors
- SQL mode requires session with database connection
- Python mode can run in subprocess for security (see EXEC_PYTHON_IN_SUBPROCESS)

### Refine Data

Follow-up transformations building on previous results.

```http
POST /api/agent/refine-data
Content-Type: application/json

{
  "token": "unique-request-id",
  "model": {...},
  "input_tables": [...],
  "dialog": [...],
  "chart_type": "bar",
  "chart_encodings": {...},
  "new_instruction": "Now filter where col2 < 100",
  "latest_data_sample": [{...}, {...}],
  "max_repair_attempts": 1,
  "agent_coding_rules": "",
  "language": "python"
}
```

**Additional Fields**:
- `dialog` (required): Conversation history from previous `derive-data` call
- `new_instruction` (required): New transformation instruction
- `latest_data_sample` (required): Current data state

**Response**: Same format as `derive-data`

**Use Case**: Multi-turn transformations, iterative refinement

### Explore Data (Streaming)

Multi-iteration exploratory data analysis with streaming results.

```http
POST /api/agent/explore-data-streaming
Content-Type: application/json

{
  "token": "unique-request-id",
  "model": {...},
  "input_tables": [...],
  "initial_plan": "Explore the relationship between col1 and col2",
  "language": "python",
  "max_iterations": 3,
  "max_repair_attempts": 1,
  "agent_exploration_rules": "",
  "agent_coding_rules": ""
}
```

**Response** (Streaming NDJSON):
```
{"token": "...", "status": "ok", "result": {"type": "iteration_start", ...}}
{"token": "...", "status": "ok", "result": {"type": "code_execution", ...}}
{"token": "...", "status": "ok", "result": {"type": "visualization", ...}}
{"token": "...", "status": "ok", "result": {"type": "completion", ...}}
```

**Notes**:
- Response is newline-delimited JSON (NDJSON)
- Each line is a separate JSON object with incremental results
- `max_iterations` controls depth of exploration (default=3)

---

## Error Handling

### Standard Error Response

```json
{
  "status": "error",
  "message": "Human-readable error description"
}
```

### Common HTTP Status Codes

- `200` - Success (even if `status: "error"` in JSON body)
- `400` - Bad request (missing parameters, invalid format)
- `401` - Unauthorized (invalid session)
- `403` - Forbidden (permission denied)
- `404` - Not found (table/resource doesn't exist)
- `409` - Conflict (table already exists)
- `500` - Internal server error (database error, agent error)
- `503` - Service unavailable (database disabled)

### Error Message Sanitization

- API keys and sensitive data are redacted from error messages
- Database errors are sanitized before returning to client
- Long error messages (>500 chars) are truncated

---

## Session Management & State

### Session Lifecycle

1. Client calls `POST /api/get-session-id` to create/retrieve session
2. Session ID is stored in Flask session cookie
3. All subsequent requests include session cookie
4. Tables are scoped to session (DuckDB database per session)
5. Session persists until database reset or server restart

### Session Storage

- **Database Enabled** (default): Session managed via Flask cookies
- **Database Disabled** (`--disable-database` flag): Client must pass `session_id` in request body

### Database Files

- Location: `$TEMP/df_{session_id}.db`
- Format: DuckDB database
- Lifecycle: Created on first table operation, persisted until explicit reset
- Management endpoints:
  - `POST /api/tables/upload-db-file` - Replace database
  - `GET /api/tables/download-db-file` - Export database
  - `POST /api/tables/reset-db-file` - Delete and reset database

---

## Data Size Limits

- **Table Upload**: Limited by Flask `MAX_CONTENT_LENGTH` (default: 16MB)
- **Rows per Table**: No hard limit, constrained by DuckDB and memory
- **Sample Size**: Default 1000 rows, configurable per request
- **Request Timeout**: Depends on server configuration (default: no timeout)

---

## Model Provider Configuration

Models are configured via environment variables in `api-keys.env`:

```bash
# Anthropic
ANTHROPIC_ENABLED=true
ANTHROPIC_API_KEY=your-key-here
ANTHROPIC_MODELS=claude-sonnet-4-20250514

# OpenAI
OPENAI_ENABLED=false
OPENAI_API_KEY=your-key-here
OPENAI_MODELS=gpt-4-turbo

# Azure OpenAI
AZURE_ENABLED=false
AZURE_API_KEY=your-key-here
AZURE_API_BASE=https://your-instance.openai.azure.com
AZURE_API_VERSION=2023-05-15
AZURE_MODELS=gpt-4

# Google Gemini
GEMINI_ENABLED=false
GEMINI_API_KEY=your-key-here
GEMINI_MODELS=gemini-pro

# Ollama (local)
OLLAMA_ENABLED=false
OLLAMA_API_BASE=http://localhost:11434
OLLAMA_MODELS=llama2
```

---

## Security Considerations

1. **Session Security**: Sessions use `secrets.token_hex(16)` for session IDs
2. **SQL Injection**: Table names and column names are validated/sanitized
3. **Code Execution**: Python code execution can be sandboxed via `--exec-python-in-subprocess`
4. **API Key Display**: Can be hidden in frontend via `--disable-display-keys`
5. **File Upload**: Can be disabled via `--disable-file-upload`
6. **Database Access**: Can be disabled via `--disable-database`

---

## Example Workflows

### Workflow 1: Upload CSV → Transform → Visualize

```bash
# 1. Create session
curl -X POST http://localhost:5000/api/get-session-id

# 2. Upload CSV (with session cookie)
curl -X POST -F "file=@data.csv" -F "table_name=sales_data" \
  http://localhost:5000/api/tables/create-table

# 3. Transform and visualize
curl -X POST -H "Content-Type: application/json" \
  -d '{
    "token": "req-001",
    "model": {"endpoint": "anthropic", "model": "claude-sonnet-4-20250514", "api_key": "***"},
    "input_tables": [{"name": "sales_data", "rows": [...]}],
    "extra_prompt": "Show monthly sales trends",
    "chart_type": "line",
    "chart_encodings": {
      "x": {"field": "month", "type": "temporal"},
      "y": {"field": "sales", "type": "quantitative"}
    }
  }' http://localhost:5000/api/agent/derive-data
```

### Workflow 2: Multi-turn Exploration

```bash
# 1. Initial transformation
curl -X POST ... /api/agent/derive-data
# Returns: {results: [{dialog: [...], data: [...]}]}

# 2. Refine based on results
curl -X POST -d '{
  "dialog": [...],  # From step 1
  "new_instruction": "Filter to top 10 only",
  ...
}' /api/agent/refine-data
```

---

## API Client Implementation Notes

For implementing an HTTP client:

1. **Session Management**:
   - Store session ID from `/api/get-session-id`
   - Include session ID in all requests (cookies or request body)
   - Handle session expiration (401 errors)

2. **Model Configuration**:
   - Load model config from environment or config file
   - Include in every `/api/agent/*` request
   - Validate model availability with `/api/agent/check-available-models`

3. **Error Handling**:
   - Retry on network errors and 5xx codes
   - Don't retry on 4xx codes (client errors)
   - Parse JSON `status` field even on HTTP 200

4. **File Uploads**:
   - Use `multipart/form-data` for `/api/tables/create-table`
   - Support CSV, Excel, JSON formats
   - Handle file size limits gracefully

5. **Streaming Responses**:
   - Parse NDJSON for `/api/agent/explore-data-streaming`
   - Handle partial JSON objects
   - Implement timeout for long-running requests

6. **Performance**:
   - Use connection pooling (httpx AsyncClient)
   - Batch table operations when possible
   - Cache session ID across requests

---

## Appendix: Full Endpoint List

### Core App Routes
- `GET /api/hello` - Health check
- `GET /api/hello-stream` - Streaming health check
- `POST /api/get-session-id` - Session management
- `GET /api/app-config` - App configuration
- `GET /api/example-datasets` - Example datasets

### Agent Routes (prefix: `/api/agent/`)
- `GET|POST /check-available-models` - List configured models
- `POST /test-model` - Test model availability
- `POST /derive-data` - Main transformation endpoint
- `POST /refine-data` - Follow-up transformations
- `POST /derive-concept-request` - Derive concept
- `POST /derive-py-concept` - Derive Python concept
- `POST /process-data-on-load` - Process data on load
- `POST /clean-data` - Clean data
- `POST /clean-data-stream` - Clean data (streaming)
- `POST /sort-data` - Sort data
- `POST /code-expl` - Explain code
- `POST /query-completion` - Query autocomplete
- `POST /explore-data-streaming` - Exploratory analysis (streaming)
- `POST /get-recommendation-questions` - Get question recommendations
- `POST /generate-report-stream` - Generate report (streaming)

### Table Routes (prefix: `/api/tables/`)
- `GET /list-tables` - List all tables
- `POST /create-table` - Upload/create table
- `GET /get-table` - Get table data (paginated)
- `POST /sample-table` - Sample table with options
- `POST /delete-table` - Delete table/view
- `POST /analyze` - Table statistics
- `POST /upload-db-file` - Upload database file
- `GET /download-db-file` - Download database file
- `POST /reset-db-file` - Reset database file
- `GET /data-loader/list-data-loaders` - List data loaders
- `POST /data-loader/list-tables` - List tables from data loader
- `POST /data-loader/ingest-data` - Ingest from data loader
- `POST /data-loader/view-query-sample` - View query sample
- `POST /data-loader/ingest-data-from-query` - Ingest from query

---

**Total Endpoints**: 35+
**Primary Use Cases**: Data transformation, visualization, exploration
**Key Dependencies**: Flask, DuckDB, LiteLLM, Pandas

