# Architecture Document: Claude Code as Data Formulator Proxy

## Document Control

**Version:** 1.0  
**Status:** Design Complete  
**Date:** November 2025  
**Audience:** Software Architects, Senior Engineers, Technical Reviewers

---

## TABLE OF CONTENTS

1. Executive Architecture Summary
2. System Architecture Overview
3. Component Architecture
4. Integration Architecture
5. Data Architecture
6. API Architecture
7. Deployment Architecture
8. Security Architecture
9. Performance Architecture
10. Reliability & Fault Tolerance
11. Monitoring & Observability
12. Design Decisions & Rationale
13. Technology Stack
14. Interface Specifications
15. State Management
16. Error Handling Strategy
17. Scalability Considerations
18. Future Architecture Evolution

---

## 1. EXECUTIVE ARCHITECTURE SUMMARY

### 1.1 Architecture Vision

This system implements a **dual-layer architecture** where Claude Code CLI serves as:
1. **Inference Engine Layer**: Replaces cloud-based LLM calls with local CLI execution
2. **User Proxy Layer**: Intelligent conversational interface orchestrating Data Formulator operations

The architecture prioritizes:
- **Zero modification** to Data Formulator's core codebase
- **Minimal latency overhead** through persistent process pooling
- **Fault tolerance** with automatic recovery and fallback mechanisms
- **Context preservation** across multi-turn conversations
- **Transparent integration** using existing LiteLLM abstraction layer

### 1.2 Key Architectural Principles

**Separation of Concerns**
- User interaction logic isolated from Data Formulator execution
- Claude Code CLI integration encapsulated in custom LiteLLM provider
- Data transformation logic remains in Data Formulator

**Loose Coupling**
- Components communicate via well-defined REST APIs
- LiteLLM abstraction prevents tight coupling to LLM provider
- Process pool manager independent of request handling

**High Cohesion**
- Intent parsing logic grouped in conversation manager
- CLI process lifecycle management centralized
- Data Formulator API client encapsulates all backend communication

**Fail-Safe Defaults**
- Fallback to standard Anthropic API when CLI unavailable
- Default configurations for all optional parameters
- Graceful degradation under load

**Performance by Design**
- Persistent process pools eliminate cold-start overhead
- Async/await throughout for maximum concurrency
- Connection pooling for Data Formulator API

### 1.3 Architecture Quality Attributes

| Quality Attribute | Target | Design Strategy |
|------------------|--------|-----------------|
| Performance | <5s response time | Persistent CLI processes, async I/O, caching |
| Scalability | 4+ concurrent users | Process pool, request queue, horizontal scaling |
| Reliability | 95% uptime | Health checks, auto-restart, fallback to API |
| Maintainability | 2-day onboarding | Modular design, clear interfaces, documentation |
| Security | Local processing | No cloud transmission, input validation, sandboxing |
| Usability | 2-min to first viz | Natural language, context awareness, smart defaults |

---

## 2. SYSTEM ARCHITECTURE OVERVIEW

### 2.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          USER SPACE                                  │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    User Terminal                               │  │
│  │  • Natural language input                                      │  │
│  │  • Visualization display                                       │  │
│  │  • Interactive refinement                                      │  │
│  └──────────────────────┬───────────────────────────────────────┘  │
│                         │                                            │
└─────────────────────────┼────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CLAUDE CODE PROXY LAYER                           │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │            Conversation Manager (Main Orchestrator)           │  │
│  │  • Intent understanding                                        │  │
│  │  • Context management                                          │  │
│  │  • Response generation                                         │  │
│  └─────┬────────────────────────────────────────────┬────────────┘  │
│        │                                              │               │
│        ▼                                              ▼               │
│  ┌──────────────────────────┐      ┌──────────────────────────────┐ │
│  │  Data Formulator Client  │      │   CLI Process Pool Manager    │ │
│  │  • API request builder   │      │   • Process lifecycle         │ │
│  │  • Response parser       │      │   • Health monitoring         │ │
│  │  • Error handling        │      │   • Load balancing            │ │
│  └──────────┬───────────────┘      └───────────┬──────────────────┘ │
│             │                                    │                    │
└─────────────┼────────────────────────────────────┼────────────────────┘
              │                                    │
              ▼                                    ▼
┌─────────────────────────────┐    ┌──────────────────────────────────┐
│   DATA FORMULATOR BACKEND   │    │    CLAUDE CODE CLI PROCESSES     │
│                             │    │                                  │
│  ┌────────────────────────┐ │    │  ┌─────────┐  ┌─────────┐      │
│  │  Flask REST API        │ │    │  │Worker 1 │  │Worker 2 │      │
│  │  • /api/transform      │ │    │  │(Sonnet) │  │(Sonnet) │      │
│  │  • /api/visualize      │ │    │  └─────────┘  └─────────┘      │
│  │  • /api/data/*         │ │    │  ┌─────────┐  ┌─────────┐      │
│  │  • /api/thread/*       │ │    │  │Worker 3 │  │Worker 4 │      │
│  └────────┬───────────────┘ │    │  │(Sonnet) │  │(Sonnet) │      │
│           │                  │    │  └─────────┘  └─────────┘      │
│  ┌────────▼───────────────┐ │    └──────────────────────────────────┘
│  │  LiteLLM Integration   │ │
│  │  • Provider routing    │ │
│  │  • Format conversion   │ │◄─── Custom Provider
│  └────────┬───────────────┘ │       (routes claude-cli/* models)
│           │                  │
│  ┌────────▼───────────────┐ │
│  │  Transformation Engine │ │
│  │  • Pandas/Polars ops   │ │
│  │  • DuckDB SQL          │ │
│  │  • Code execution      │ │
│  └────────┬───────────────┘ │
│           │                  │
│  ┌────────▼───────────────┐ │
│  │  Visualization Engine  │ │
│  │  • Vega-Lite specs     │ │
│  │  • Chart rendering     │ │
│  └────────────────────────┘ │
└─────────────────────────────┘
```

### 2.2 Architecture Layers

**Layer 1: User Interaction Layer**
- Terminal/CLI interface
- Natural language input processing
- Visualization display (text/browser)

**Layer 2: Orchestration Layer (Claude Code Proxy)**
- Conversation state management
- Intent parsing and understanding
- Data Formulator API orchestration
- Response interpretation

**Layer 3: LLM Inference Layer (Claude Code CLI Pool)**
- Persistent CLI process management
- Request queuing and load balancing
- Health monitoring and auto-recovery

**Layer 4: Integration Layer (Custom LiteLLM Provider)**
- Request format translation (LiteLLM ↔ CLI)
- Response format translation (CLI ↔ LiteLLM)
- Model routing logic

**Layer 5: Execution Layer (Data Formulator)**
- Data transformation execution
- Visualization generation
- Data storage and retrieval

### 2.3 Communication Patterns

**Synchronous Communication:**
- User → Conversation Manager (stdin/stdout)
- Conversation Manager → Data Formulator API (HTTP REST)
- Data Formulator → LiteLLM → Custom Provider (function calls)

**Asynchronous Communication:**
- Custom Provider → CLI Process Pool (async/await with queue)
- CLI Process Pool → Individual Workers (subprocess communication)

**Event-Driven:**
- Health check events (periodic polling)
- Process failure events (triggers restart)
- Queue full events (triggers backpressure)

---

## 3. COMPONENT ARCHITECTURE

### 3.1 Conversation Manager Component

**Responsibility:** Primary orchestrator that manages user interaction and coordinates all system components.

**Sub-Components:**

#### 3.1.1 Intent Parser
**Purpose:** Extract structured intent from natural language input

**Input:** Raw user text  
**Output:** Structured intent object

```
IntentObject {
  intent_type: "visualize" | "transform" | "filter" | "explore" | "modify"
  target_chart_type: "bar" | "line" | "scatter" | null
  target_fields: [string]
  filters: FilterCondition[]
  aggregations: AggregationSpec[]
  temporal_scope: TimeRange | null
  reference_previous: boolean
}
```

**Design Decisions:**
- Use Claude Code's native understanding (no separate NLP library)
- Maintain intent history for context resolution
- Support ambiguity detection and clarification requests

#### 3.1.2 Context Manager
**Purpose:** Maintain conversation state and dataset context

**State Schema:**
```
ConversationContext {
  session_id: uuid
  user_id: string
  messages: Message[]  // Full conversation history
  current_dataset: DatasetMetadata
  transformation_history: Transformation[]
  active_visualizations: Visualization[]
  user_preferences: UserPreferences
  last_intent: IntentObject
}

DatasetMetadata {
  name: string
  schema: ColumnSchema[]
  row_count: int
  sample_rows: DataFrame
  loaded_at: timestamp
}

ColumnSchema {
  name: string
  dtype: "numeric" | "categorical" | "datetime" | "boolean"
  null_count: int
  unique_values: int
  sample_values: any[]
}
```

**Context Window Management:**
- Keep full conversation history (up to 20 turns)
- Summarize older history when approaching token limits
- Always preserve: current dataset schema, active transformations
- Compress: redundant explanations, successful operations

#### 3.1.3 Operation Generator
**Purpose:** Translate intent into Data Formulator API calls

**Input:** IntentObject + ConversationContext  
**Output:** DataFormulatorRequest

```
DataFormulatorRequest {
  endpoint: "/api/transform" | "/api/visualize"
  payload: {
    instruction: string  // Natural language for Data Formulator's LLM
    data_context: {
      schema: ColumnSchema[]
      sample_rows: any[][]
    }
    transformation_spec: {
      operations: Operation[]
      required_fields: string[]
    }
    visualization_spec: {
      chart_type: string
      encoding: EncodingMap
      properties: ChartProperties
    }
  }
}
```

**Design Pattern:** Template Method
- Base template for common operations
- Specialized templates for chart types
- Validation before sending to Data Formulator

#### 3.1.4 Response Interpreter
**Purpose:** Convert Data Formulator results into natural language explanations

**Input:** Data Formulator API response + visualization result  
**Output:** User-facing explanation + visualization

**Interpretation Strategy:**
1. **Quantitative Analysis**: Extract key statistics (trends, outliers, comparisons)
2. **Qualitative Description**: Describe patterns in natural language
3. **Insight Generation**: Identify non-obvious findings
4. **Follow-up Suggestions**: Recommend related analyses

**Example Flow:**
```
Data Formulator Response:
{
  "code": "df.groupby('region').sum('sales')",
  "result": DataFrame with regional sales,
  "visualization": Vega-Lite spec
}

↓ Response Interpreter ↓

User Explanation:
"I've aggregated sales by region. The West region leads with $2.3M (34% of total),
followed by East at $1.9M (28%). The South region shows lowest performance at $1.1M.
Would you like to see how these regions performed over time?"
```

### 3.2 Data Formulator Client Component

**Responsibility:** Abstract all interactions with Data Formulator backend API

**Interface:**
```
DataFormulatorClient {
  // Data operations
  load_data(file_path: str) -> DatasetID
  get_schema(dataset_id: str) -> ColumnSchema[]
  get_sample(dataset_id: str, n: int) -> DataFrame
  
  // Transformations
  transform(dataset_id: str, instruction: str, context: dict) -> TransformResult
  
  // Visualizations
  visualize(dataset_id: str, chart_spec: dict) -> VisualizationResult
  
  // Thread management
  create_branch(thread_id: str, from_step: int) -> ThreadID
  get_history(thread_id: str) -> TransformationHistory
  
  // Health
  health_check() -> HealthStatus
}
```

**Design Decisions:**
- Connection pooling (maintain 5 persistent connections)
- Automatic retry with exponential backoff (max 3 attempts)
- Timeout configuration per endpoint type (short for health, long for transforms)
- Request/response logging for debugging
- Circuit breaker pattern for fault isolation

**Error Handling Strategy:**
- Network errors → retry
- 4xx errors → return to user (bad request)
- 5xx errors → retry then fallback
- Timeout → retry with increased timeout

### 3.3 CLI Process Pool Manager Component

**Responsibility:** Manage lifecycle of Claude Code CLI processes for optimal performance

**Architecture:**
```
CLIProcessPoolManager
│
├── Process Pool (4 workers by default)
│   ├── Worker 1 (CLIProcess instance)
│   ├── Worker 2 (CLIProcess instance)
│   ├── Worker 3 (CLIProcess instance)
│   └── Worker 4 (CLIProcess instance)
│
├── Request Queue (async.Queue, max 20)
│
├── Health Monitor (background task)
│   └── Checks every 60 seconds
│
└── Load Balancer (round-robin)
```

**CLIProcess Instance:**
```
CLIProcess {
  process_id: uuid
  subprocess: Popen handle
  status: "idle" | "busy" | "failed"
  current_request_id: uuid | null
  total_requests_handled: int
  last_health_check: timestamp
  failure_count: int
}
```

**Lifecycle Management:**

**Initialization:**
1. Spawn subprocess: `claude --model claude-sonnet-4-20250514 --interactive`
2. Wait for ready signal
3. Perform health check (send simple prompt, verify response)
4. Add to available pool

**Request Handling:**
1. Get available worker from pool (or wait in queue)
2. Mark worker as busy
3. Send prompt via stdin
4. Read response from stdout until delimiter
5. Parse and return response
6. Mark worker as idle
7. Return to pool

**Health Monitoring:**
- Every 60 seconds: send health ping to each worker
- If no response in 5 seconds: mark as failed
- Failed workers: terminate and respawn
- Track failure rate: if >50% fail, alert and disable pool

**Graceful Shutdown:**
1. Stop accepting new requests
2. Wait for in-flight requests to complete (max 30s)
3. Send SIGTERM to all workers
4. Wait 5s for graceful exit
5. Send SIGKILL to remaining processes

**Design Rationale:**
- Persistent processes eliminate 800ms spawn overhead per request
- Queue prevents request rejection under load
- Health monitoring ensures reliability
- Automatic restart handles transient failures

### 3.4 Custom LiteLLM Provider Component

**Responsibility:** Integrate Claude Code CLI into Data Formulator's LiteLLM abstraction layer

**Integration Point:**
Data Formulator calls `litellm.completion(model="anthropic/claude-sonnet-4")` 
→ Custom provider intercepts calls to `claude-cli/*` models
→ Routes to CLI Process Pool instead of API

**Provider Interface (LiteLLM Contract):**
```
CustomProvider {
  completion(
    model: str,
    messages: List[Message],
    max_tokens: int,
    temperature: float,
    **kwargs
  ) -> ModelResponse
  
  acompletion(
    model: str,
    messages: List[Message],
    max_tokens: int,
    temperature: float,
    **kwargs
  ) -> Awaitable[ModelResponse]
}
```

**Translation Logic:**

**Request Translation (LiteLLM → CLI):**
```
Input:
{
  "model": "claude-cli/claude-sonnet-4-20250514",
  "messages": [
    {"role": "system", "content": "You are a data scientist..."},
    {"role": "user", "content": "Generate code to calculate growth rate"}
  ],
  "max_tokens": 2048
}

Translated CLI Command:
claude --model claude-sonnet-4-20250514 \
  --max-tokens 2048 \
  --prompt "System: You are a data scientist...

User: Generate code to calculate growth rate"
```

**Response Translation (CLI → LiteLLM):**
```
CLI Output (text):
"To calculate growth rate, use this pandas code:
df['growth_rate'] = (df['current'] - df['previous']) / df['previous'] * 100"

Translated ModelResponse:
{
  "id": "cli-abc123",
  "object": "chat.completion",
  "created": 1701234567,
  "model": "claude-sonnet-4-20250514",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "To calculate growth rate, use this pandas code:..."
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 150,  // Estimated
    "completion_tokens": 85,
    "total_tokens": 235
  }
}
```

**Design Decisions:**
- Async implementation to match Data Formulator's async code
- Token counting via approximation (4 chars ≈ 1 token)
- Preserve message history for multi-turn conversations
- Map unsupported parameters to closest CLI equivalent
- Fall back to standard API if CLI unavailable (circuit breaker pattern)

---

## 4. INTEGRATION ARCHITECTURE

### 4.1 Integration Strategy: Adapter Pattern

**Pattern Choice Rationale:**
- Data Formulator expects standard LiteLLM interface
- Claude Code CLI has different interface (subprocess, text-based)
- Adapter bridges the gap without modifying either system

**Adapter Layers:**

#### Layer 1: LiteLLM Provider Adapter
- Implements LiteLLM provider interface
- Routes `claude-cli/*` model calls
- Maintains compatibility with Data Formulator

#### Layer 2: CLI Communication Adapter
- Handles subprocess stdin/stdout
- Converts Python objects ↔ text streams
- Manages process lifecycle

#### Layer 3: Protocol Adapter
- Translates REST/JSON (Data Formulator) ↔ CLI text
- Handles format differences (structured vs unstructured)

### 4.2 Integration Points

**Integration Point 1: LiteLLM Extension**
```
Data Formulator → litellm.completion()
                     ↓
          [LiteLLM Router]
                     ↓
         (checks model prefix)
                     ↓
    "claude-cli/*" → Custom Provider → CLI Pool
    "anthropic/*"  → Standard Anthropic API
    "openai/*"     → OpenAI API
```

**Registration Method:** Callback Hook
- Use LiteLLM's custom provider registration
- No monkey-patching (maintainable)
- Clean separation of concerns

**Integration Point 2: Data Formulator REST API**
```
Conversation Manager → HTTP Client
                          ↓
               [Connection Pool]
                          ↓
              Data Formulator Flask App
                          ↓
                [Router Middleware]
                          ↓
            /api/transform | /api/visualize | etc.
```

**Communication Protocol:** REST/JSON over HTTP
- Standard HTTP 1.1
- JSON request/response bodies
- Keep-alive connections
- Compression enabled (gzip)

**Integration Point 3: Claude Code CLI**
```
CLI Pool Manager → Subprocess.Popen
                       ↓
              [stdin/stdout pipes]
                       ↓
              Claude CLI Process
                       ↓
              [text-based protocol]
```

**Communication Protocol:** Stdio Text Streams
- UTF-8 encoding
- Newline-delimited messages
- Special delimiters for message boundaries (`__END__`)
- No shared memory (isolation)

### 4.3 Failure Isolation

**Bulkhead Pattern:** Isolate component failures

```
User Request
    ↓
[Circuit Breaker: CLI Pool]
    ↓ (if open)
[Fallback: Standard Anthropic API]
    ↓
Data Formulator Backend
    ↓ (if fails)
[Return error to user with suggestions]
```

**Circuit Breaker States:**
- **Closed (Normal)**: Requests flow through CLI pool
- **Open (Failure)**: Requests bypass to fallback API
- **Half-Open (Testing)**: Allow 1 request to test recovery

**Trigger Conditions:**
- Open circuit if: 5 consecutive failures OR 50% error rate in 60s window
- Close circuit if: 3 consecutive successes in half-open state
- Timeout: 60 seconds before attempting half-open

---

## 5. DATA ARCHITECTURE

### 5.1 Data Flow Diagram

```
CSV Upload
    ↓
[File Validation]
    ↓
Data Formulator Backend
    ↓
[Load into Pandas DataFrame]
    ↓
[Schema Extraction]
    ↓
┌──────────────────────────┐
│  In-Memory Data Store    │
│  • DataFrame in memory   │
│  • Schema cache          │
│  • Sample cache (1000)   │
└──────────────────────────┘
    ↓
[User Request: Transform]
    ↓
Conversation Manager
    ↓
[Extract Schema + Sample]
    ↓
LLM (via CLI or API)
    ↓
[Generated Transformation Code]
    ↓
Data Formulator Execution
    ↓
[Execute pandas/DuckDB code]
    ↓
[New DataFrame Result]
    ↓
[Visualization via Vega-Lite]
    ↓
Display to User
```

### 5.2 Data Stores

#### 5.2.1 In-Memory Data Store (Data Formulator)
**Technology:** Pandas DataFrame / Polars DataFrame  
**Scope:** Per-session  
**Lifecycle:** Loaded on user upload, persists until session ends

**Schema:**
```
Dataset {
  id: uuid
  name: string
  dataframe: DataFrame (actual data)
  metadata: {
    row_count: int
    column_count: int
    memory_usage_mb: float
    loaded_at: timestamp
  }
}
```

**Size Limits:**
- Max 100,000 rows by default (configurable)
- Max 100 MB file upload
- Automatic sampling for large datasets

#### 5.2.2 Conversation State Store (Conversation Manager)
**Technology:** In-memory Python dict  
**Scope:** Per-session  
**Lifecycle:** Created on first message, persists until idle timeout (30 min)

**Schema:**
```
SessionStore = {
  session_id: ConversationContext
}

ConversationContext (see 3.1.2)
```

**Persistence:** None (stateless, reconstructible from history if needed)

#### 5.2.3 Transformation History (Data Formulator)
**Technology:** In-memory list  
**Structure:** Thread-based branching tree

```
Thread {
  thread_id: uuid
  parent_thread_id: uuid | null
  transformations: [
    {
      step: int
      instruction: string
      code: string
      result_schema: ColumnSchema[]
      timestamp: datetime
    }
  ]
}
```

**Branch Support:** User can create new branch from any step

### 5.3 Data Transformation Pipeline

**Stage 1: Data Loading**
```
CSV File → Pandas read_csv() → DataFrame → Validate schema → Store
```

**Validation Checks:**
- File size within limits
- Valid CSV format
- At least 1 row of data
- Column names not empty
- No entirely null columns

**Stage 2: Schema Analysis**
```
DataFrame → Column type inference → Null count → Unique values → Sample extraction → Schema object
```

**Type Inference Rules:**
- All numeric → "numeric"
- All datetime-parseable → "datetime"
- <20 unique values → "categorical"
- Boolean values only → "boolean"
- Else → "string"

**Stage 3: Transformation Execution**
```
User Intent → LLM generates code → Code validation → Sandboxed execution → Result verification
```

**Sandboxing:**
- Restricted imports (only pandas, numpy, datetime)
- No file I/O operations
- No network operations
- Execution timeout (30 seconds)
- Memory limit enforcement

**Stage 4: Visualization Generation**
```
Transformed data → Chart spec generation → Vega-Lite compilation → Render
```

---

## 6. API ARCHITECTURE

### 6.1 Data Formulator REST API

**Base URL:** `http://localhost:5000/api`

#### 6.1.1 Data Endpoints

**POST /api/data/load**
```
Request:
{
  "file": multipart/form-data (CSV file),
  "options": {
    "delimiter": ",",
    "encoding": "utf-8",
    "header": true
  }
}

Response:
{
  "dataset_id": "uuid",
  "metadata": {
    "name": "sales_data.csv",
    "rows": 5000,
    "columns": 12,
    "schema": [...]
  }
}
```

**GET /api/data/{dataset_id}/schema**
```
Response:
{
  "columns": [
    {
      "name": "sales",
      "dtype": "numeric",
      "null_count": 5,
      "unique_values": 4850,
      "sample_values": [120.5, 340.2, ...]
    },
    ...
  ]
}
```

**GET /api/data/{dataset_id}/sample?n=100**
```
Response:
{
  "rows": [
    {"region": "West", "sales": 120.5, "date": "2024-01-01"},
    ...
  ]
}
```

#### 6.1.2 Transformation Endpoints

**POST /api/transform**
```
Request:
{
  "dataset_id": "uuid",
  "instruction": "Calculate year-over-year growth by region",
  "context": {
    "schema": [...],
    "sample_rows": [...]
  },
  "model": "claude-cli/claude-sonnet-4-20250514"
}

Response:
{
  "transformation_id": "uuid",
  "code": "df['yoy_growth'] = ...",
  "result_dataset_id": "uuid",
  "execution_time_ms": 1200,
  "result_preview": [...]
}
```

#### 6.1.3 Visualization Endpoints

**POST /api/visualize**
```
Request:
{
  "dataset_id": "uuid",
  "chart_spec": {
    "chart_type": "bar",
    "encoding": {
      "x": {"field": "region", "type": "nominal"},
      "y": {"field": "sales", "type": "quantitative"}
    },
    "properties": {
      "title": "Sales by Region",
      "width": 600,
      "height": 400
    }
  }
}

Response:
{
  "visualization_id": "uuid",
  "vega_lite_spec": {...},
  "rendered_url": "http://localhost:5000/viz/uuid.html",
  "png_url": "http://localhost:5000/viz/uuid.png"
}
```

#### 6.1.4 Thread Management Endpoints

**POST /api/thread/branch**
```
Request:
{
  "thread_id": "uuid",
  "from_step": 3,
  "description": "Try different aggregation"
}

Response:
{
  "new_thread_id": "uuid",
  "branched_from": "uuid",
  "current_step": 3
}
```

**GET /api/thread/{thread_id}/history**
```
Response:
{
  "transformations": [
    {
      "step": 1,
      "instruction": "Load data",
      "timestamp": "2024-01-15T10:30:00Z"
    },
    ...
  ]
}
```

### 6.2 Internal API: Conversation Manager ↔ CLI Pool

**Interface:** Python async function calls (not REST)

```
async def execute_completion(
    messages: List[Message],
    model: str,
    max_tokens: int,
    timeout: int
) -> CompletionResponse

async def health_check() -> bool

async def get_pool_status() -> PoolStatus {
  "available_workers": int,
  "busy_workers": int,
  "queue_depth": int,
  "total_requests_handled": int
}
```

---

## 7. DEPLOYMENT ARCHITECTURE

### 7.1 Deployment Models

#### Model 1: Single-Machine Development
```
┌─────────────────────────────────────────┐
│          Developer Machine              │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │   Terminal (User Interface)     │   │
│  └──────────────┬──────────────────┘   │
│                 │                       │
│  ┌──────────────▼──────────────────┐   │
│  │  Conversation Manager Process   │   │
│  │  (Python)                        │   │
│  └──────────┬──────────────────────┘   │
│             │                           │
│  ┌──────────▼──────────────────────┐   │
│  │  CLI Process Pool (4 workers)   │   │
│  └──────────┬──────────────────────┘   │
│             │                           │
│  ┌──────────▼──────────────────────┐   │
│  │  Data Formulator Backend        │   │
│  │  (Flask on port 5000)           │   │
│  └─────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
```

**Pros:** Simple setup, no network complexity  
**Cons:** Limited scalability, single point of failure  
**Use Case:** Development, testing, single-user analysis

#### Model 2: Multi-User Server
```
┌───────────────────────┐  ┌───────────────────────┐  ┌───────────────────────┐
│   User Terminal 1     │  │   User Terminal 2     │  │   User Terminal 3     │
└──────────┬────────────┘  └──────────┬────────────┘  └──────────┬────────────┘
           │                          │                          │
           └──────────────────────────┼──────────────────────────┘
                                      │
                         ┌────────────▼────────────┐
                         │   Load Balancer (nginx) │
                         └────────────┬────────────┘
                                      │
           ┌──────────────────────────┼──────────────────────────┐
           │                          │                          │
┌──────────▼──────────┐  ┌────────────▼────────┐  ┌─────────────▼─────────┐
│ Conversation Mgr 1  │  │ Conversation Mgr 2  │  │ Conversation Mgr 3    │
│ + CLI Pool          │  │ + CLI Pool          │  │ + CLI Pool            │
└──────────┬──────────┘  └────────────┬────────┘  └─────────────┬─────────┘
           │                          │                          │
           └──────────────────────────┼──────────────────────────┘
                                      │
                         ┌────────────▼────────────┐
                         │ Data Formulator Backend │
                         │ (Shared Instance)       │
                         └─────────────────────────┘
```

**Pros:** Supports multiple concurrent users, load distribution  
**Cons:** More complex setup, session affinity needed  
**Use Case:** Team/organizational deployment

#### Model 3: Containerized (Docker Compose)
```
docker-compose.yml:
  services:
    - conversation-manager (Claude Code proxy)
    - data-formulator (Backend)
    - nginx (Reverse proxy)
```

**Pros:** Reproducible, portable, easy scaling  
**Cons:** Container overhead, networking complexity  
**Use Case:** Production deployment, cloud environments

### 7.2 Process Management

**Development:** Direct Python execution
```bash
python conversation_manager.py &
python -m data_formulator.app &
```

**Production:** Supervisor or systemd
```ini
[program:conversation_manager]
command=/usr/bin/python3 /opt/app/conversation_manager.py
directory=/opt/app
user=appuser
autostart=true
autorestart=true
stderr_logfile=/var/log/conversation_manager.err.log
stdout_logfile=/var/log/conversation_manager.out.log

[program:data_formulator]
command=/usr/bin/gunicorn -w 4 -b 0.0.0.0:5000 data_formulator.app:app
directory=/opt/data-formulator
user=appuser
autostart=true
autorestart=true
```

### 7.3 Network Architecture

**Port Allocation:**
- 5000: Data Formulator Flask API (internal)
- 8080: Conversation Manager (user-facing)
- 8081: Health check endpoint
- 9090: Metrics endpoint (Prometheus)

**Firewall Rules:**
- Allow incoming on 8080 (user connections)
- Block 5000 from external (internal API only)
- Allow 8081, 9090 from monitoring subnet only

**DNS/Service Discovery:**
- Development: localhost
- Production: service names in container network or internal DNS

---

## 8. SECURITY ARCHITECTURE

### 8.1 Threat Model

**Threats Considered:**

1. **Malicious User Input**
   - SQL injection via data operations
   - Code injection via transformation requests
   - Path traversal in file operations
   - DoS via resource exhaustion

2. **Data Exposure**
   - Sensitive data in logs
   - Data leakage between user sessions
   - Credentials in error messages

3. **Process Compromise**
   - CLI process escape
   - Privilege escalation
   - Unauthorized data access

**Threats Out of Scope:**
- Network-level attacks (handled by infrastructure)
- Physical access (handled by OS security)
- DDoS (handled by reverse proxy/CDN)

### 8.2 Security Controls

#### Defense in Depth: Multiple Layers

**Layer 1: Input Validation**
```
User Input
    ↓
[Sanitization]
    ↓
[Schema Validation]
    ↓
[Business Logic Validation]
    ↓
[Length/Size Limits]
```

**Validation Rules:**
- File uploads: Max 100 MB, CSV/Excel only, scan for malware
- Text inputs: Max 10,000 chars, UTF-8 only, no control characters
- Field names: Alphanumeric + underscore only, max 64 chars
- SQL fragments: Whitelist only (no raw SQL from user)

**Layer 2: Sandboxed Execution**

**Data Formulator Sandbox:**
- Restricted Python environment
- No `__import__`, `eval`, `exec` available
- Whitelist of allowed modules: pandas, numpy, datetime
- No file system access (except temp dir)
- No network access
- Execution timeout: 30 seconds
- Memory limit: 1 GB per transformation

**Claude CLI Isolation:**
- Each process runs as non-privileged user
- No shared file system access
- Communication only via stdio (no sockets)
- Process monitoring for suspicious activity

**Layer 3: Session Isolation**
- Each user session: unique ID, separate memory space
- Data isolation: User A cannot access User B's datasets
- Process isolation: CLI workers shared but input/output separated

**Layer 4: Audit Logging**
- All user actions logged with timestamp, user ID, session ID
- All data operations logged (transformations, visualizations)
- All errors logged with context (no sensitive data)
- Log rotation and retention policy (30 days)

### 8.3 Data Privacy

**Data Classification:**
- **Public**: Example datasets, documentation
- **Internal**: System logs, metrics
- **Confidential**: User-uploaded datasets, analysis results
- **Restricted**: API keys, authentication tokens

**Privacy Controls:**

**At Rest:**
- User datasets: In-memory only (never persisted to disk)
- Session state: In-memory only
- Logs: Stored on disk with restrictive permissions (chmod 600)
- Configuration: Environment variables, not in code

**In Transit:**
- Internal communication: HTTP (localhost only, not exposed)
- External communication (if any): HTTPS with TLS 1.3
- No data sent to external services (all processing local)

**Data Retention:**
- User datasets: Deleted on session end or 30-min idle timeout
- Conversation history: Deleted on session end
- Logs: Retained 30 days, then auto-deleted
- No backups of user data (ephemeral by design)

### 8.4 Authentication & Authorization

**Development Mode:**
- No authentication (single-user, localhost only)

**Multi-User Mode:**
- Authentication: Delegated to Claude Code CLI authentication
- Authorization: User can only access own datasets/sessions
- API tokens: Short-lived (1 hour), rotated automatically

**Service-to-Service:**
- Data Formulator API: No auth needed (internal only, firewall protected)
- Claude CLI: OS-level process isolation

---

## 9. PERFORMANCE ARCHITECTURE

### 9.1 Performance Budget

| Operation | Target | Rationale |
|-----------|--------|-----------|
| Simple visualization (e.g., bar chart) | <3s | User expectation for real-time feel |
| Complex transformation (e.g., joins) | <10s | Acceptable for analytical operations |
| Dataset load (10K rows) | <2s | Initial setup, one-time cost |
| Intent parsing | <500ms | Feels instant to user |
| CLI pool initialization | <10s | Startup overhead, amortized over session |

### 9.2 Performance Optimization Strategies

#### Strategy 1: Process Pooling (Eliminates Cold Start)

**Problem:** Spawning Claude CLI subprocess takes ~800ms per request

**Solution:** Maintain 4 persistent processes, reuse across requests

**Impact:**
- Before: 800ms spawn + 2000ms inference = 2.8s total
- After: 0ms spawn + 2000ms inference = 2.0s total
- **Improvement: 28% faster**

#### Strategy 2: Async I/O (Maximizes Concurrency)

**Problem:** Synchronous blocking on subprocess I/O limits throughput

**Solution:** Use asyncio for all I/O operations

**Impact:**
- Sequential: 4 requests × 2s = 8s total
- Concurrent: 4 requests in parallel = 2s total
- **Improvement: 4x throughput**

#### Strategy 3: Connection Pooling (Reduces HTTP Overhead)

**Problem:** Creating new HTTP connection for each Data Formulator API call

**Solution:** Maintain persistent connection pool (5 connections)

**Impact:**
- Connection establishment: ~50ms per request
- Keep-alive reuse: ~5ms per request
- **Improvement: 45ms saved per request**

#### Strategy 4: Caching (Avoids Redundant Computation)

**Cache Layers:**

**Schema Cache:**
- Cache dataset schema for 5 minutes
- Invalidate on data transformation
- Saves ~200ms per request (avoids DataFrame.dtypes computation)

**Sample Cache:**
- Cache first 1000 rows for context
- Refreshed only on data load
- Saves ~100ms per request (avoids DataFrame.head() call)

**Visualization Cache:**
- Cache Vega-Lite specs by hash of (data + chart_spec)
- Avoids re-rendering identical charts
- Saves ~500ms for unchanged visualizations

#### Strategy 5: Lazy Loading (Defers Expensive Operations)

**Pattern:**
- Don't load full dataset schema until needed
- Don't compute statistics (describe) until requested
- Don't render visualization until user asks

**Impact:**
- Faster initial response (defer work)
- Better resource utilization (only compute what's needed)

### 9.3 Resource Management

**Memory Management:**
- Dataset size limit: 100,000 rows (configurable)
- CLI process memory limit: 2 GB per worker
- Total system memory target: <8 GB for 4 workers + Data Formulator

**CPU Management:**
- CLI workers: CPU-bound (use all available cores)
- Data Formulator: CPU-bound for transformations
- Strategy: Limit worker count to CPU core count

**Disk I/O:**
- Minimize disk writes (use in-memory data structures)
- Logs written asynchronously (non-blocking)
- No temporary file creation for datasets

### 9.4 Performance Monitoring

**Key Metrics:**
```
- request_latency_seconds (histogram, p50/p95/p99)
- cli_pool_queue_depth (gauge)
- cli_worker_utilization (gauge, percentage)
- transformation_execution_time_seconds (histogram)
- dataset_size_rows (gauge)
- memory_usage_mb (gauge)
- error_rate (counter)
```

**SLO (Service Level Objectives):**
- 95% of simple requests complete in <5s
- 99% of requests complete in <15s
- 99.9% uptime during business hours

**Alerting Thresholds:**
- p95 latency >10s for 5 minutes → alert
- Error rate >5% for 5 minutes → alert
- Memory usage >80% → warning
- CLI worker failure rate >30% → critical alert

---

## 10. RELIABILITY & FAULT TOLERANCE

### 10.1 Failure Modes & Recovery

**Failure Mode 1: CLI Process Crash**

**Detection:** Health check fails (no response in 5s)

**Recovery:**
1. Mark process as failed
2. Remove from available pool
3. Log failure with diagnostics
4. Spawn new replacement process
5. Verify new process healthy
6. Add to available pool

**User Impact:** Current request fails with error, retry succeeds

**MTTR (Mean Time To Recovery):** ~10 seconds

**Failure Mode 2: Data Formulator Backend Unavailable**

**Detection:** HTTP connection refused or timeout

**Recovery:**
1. Retry request (exponential backoff: 1s, 2s, 4s)
2. If 3 retries fail, open circuit breaker
3. Return error to user with suggestion to retry
4. Background health check every 30s
5. Close circuit breaker when health check passes

**User Impact:** Request fails after ~7s, user asked to retry

**MTTR:** Depends on Data Formulator recovery (typically <60s)

**Failure Mode 3: Queue Full (Load Spike)**

**Detection:** Request queue depth exceeds 20

**Recovery:**
1. Reject new requests with HTTP 503
2. Include Retry-After header (30 seconds)
3. Log overload event
4. Alert if sustained >5 minutes

**User Impact:** "System busy, please retry" message

**Prevention:**
- Scale CLI pool size based on load
- Implement request throttling per user

**Failure Mode 4: Memory Exhaustion**

**Detection:** System memory usage >90%

**Recovery:**
1. Stop accepting new requests
2. Complete in-flight requests
3. Force garbage collection
4. Evict oldest session states
5. Resume accepting requests when memory <70%

**User Impact:** Temporary service unavailability (1-2 minutes)

**Prevention:**
- Enforce dataset size limits
- Session timeout (30 min idle)
- Aggressive garbage collection

**Failure Mode 5: Transformation Code Error**

**Detection:** Exception during pandas code execution

**Recovery:**
1. Catch exception in sandbox
2. Parse error message
3. Return user-friendly explanation
4. Suggest corrective action
5. Preserve session state (no data loss)

**User Impact:** Error message with guidance, can retry with different input

**Example:**
```
Error: Column 'sales_amount' not found

Suggestion: The dataset has columns: ['region', 'revenue', 'date'].
Did you mean 'revenue' instead of 'sales_amount'?
```

### 10.2 High Availability Design

**Single Point of Failure Analysis:**

| Component | SPOF? | Mitigation |
|-----------|-------|------------|
| Conversation Manager | Yes | Active-passive failover, quick restart |
| CLI Process Pool | No | 4 workers, failure isolated per worker |
| Data Formulator | Yes | Health checks, auto-restart, circuit breaker |
| User Terminal | N/A | Client-side, user responsibility |

**Availability Calculation:**
```
Target: 95% uptime (business hours: 8 hours/day × 5 days/week)

Component Availability:
- CLI workers (individual): 99% (1 failure per 100 requests)
- CLI pool (4 workers): 99.99% (needs all 4 to fail simultaneously)
- Data Formulator: 98% (occasional restarts)
- Conversation Manager: 99% (stable Python process)

System Availability = 0.9999 × 0.98 × 0.99 = 97% (exceeds target)
```

### 10.3 Data Durability

**Durability Guarantees:**
- User datasets: **NOT DURABLE** (in-memory only, lost on restart)
- Session state: **NOT DURABLE** (in-memory only, lost on restart)
- Logs: **DURABLE** (persisted to disk, rotated, archived)

**Design Rationale:**
- This is an analysis tool, not a database
- Users upload data for temporary analysis
- No expectation of long-term storage
- Simplifies architecture (no persistence layer needed)

**User Expectations:**
- Clear communication: "Your data is only in memory for this session"
- Recommendation: Save results (visualizations, code) manually
- Future enhancement: Optional persistence to user's storage

---

## 11. MONITORING & OBSERVABILITY

### 11.1 Observability Principles

**Three Pillars:**

1. **Logs**: Detailed event records for debugging
2. **Metrics**: Quantitative measurements for alerting
3. **Traces**: Request flow across components

### 11.2 Logging Architecture

**Log Levels:**
- DEBUG: Detailed diagnostics (request/response bodies)
- INFO: Normal operations (requests received, completed)
- WARNING: Recoverable issues (retries, fallbacks)
- ERROR: Failures requiring attention (exceptions, crashes)

**Log Structure (JSON):**
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "component": "conversation_manager",
  "session_id": "abc-123",
  "user_id": "user_456",
  "message": "Transform request completed",
  "context": {
    "instruction": "Group by region",
    "execution_time_ms": 1234,
    "result_rows": 5
  }
}
```

**Log Destinations:**
- Development: stdout (colored, human-readable)
- Production: File (JSON, machine-parseable) + stdout

**Log Aggregation:**
- Local: Logrotate (keep 30 days, compress old logs)
- Centralized (optional): Elasticsearch/Loki for multi-instance

### 11.3 Metrics Architecture

**Metrics Backend:** Prometheus (pull model)

**Exposed Metrics:**

```
# Request metrics
http_requests_total{endpoint, method, status} - Counter
http_request_duration_seconds{endpoint} - Histogram

# CLI pool metrics
cli_pool_workers_available - Gauge
cli_pool_workers_busy - Gauge
cli_pool_queue_depth - Gauge
cli_pool_requests_total{status} - Counter
cli_pool_request_duration_seconds - Histogram

# Data Formulator metrics
df_api_requests_total{endpoint, status} - Counter
df_api_duration_seconds{endpoint} - Histogram
df_transformations_total{success} - Counter
df_transformation_duration_seconds - Histogram

# System metrics
process_cpu_usage_percent - Gauge
process_memory_usage_bytes - Gauge
process_open_file_descriptors - Gauge
```

**Metrics Endpoint:**
- URL: `http://localhost:9090/metrics`
- Format: Prometheus text format
- Authentication: Internal network only

**Dashboard:** Grafana (pre-built dashboard template)

### 11.4 Distributed Tracing

**Trace Context Propagation:**
- Generate trace_id on first request
- Pass through all components (conversation manager → CLI pool → Data Formulator)
- Include in all logs and metrics

**Trace Spans:**
```
Trace: User visualization request
  Span: Conversation manager processing (2100ms)
    Span: Intent parsing (150ms)
    Span: CLI completion (1800ms)
      Span: Queue wait (50ms)
      Span: CLI execution (1750ms)
    Span: Data Formulator API call (1200ms)
      Span: Transformation execution (1100ms)
      Span: Visualization generation (100ms)
    Span: Response formatting (50ms)
```

**Tracing Backend (Optional):** Jaeger or Zipkin

### 11.5 Health Checks

**Liveness Probe:** Is the service running?
- Endpoint: `GET /health/live`
- Check: Process is responding
- Response: `200 OK` or `503 Service Unavailable`

**Readiness Probe:** Is the service ready to accept requests?
- Endpoint: `GET /health/ready`
- Checks:
  - CLI pool has at least 1 available worker
  - Data Formulator backend is reachable
  - Queue depth <20
- Response: `200 OK` or `503 Not Ready`

**Deep Health Check:** Comprehensive diagnostic
- Endpoint: `GET /health/deep`
- Checks:
  - All CLI workers responding
  - Data Formulator all endpoints healthy
  - Memory usage <80%
  - No recent crashes
- Response:
```json
{
  "status": "healthy",
  "components": {
    "cli_pool": {"status": "healthy", "available_workers": 4},
    "data_formulator": {"status": "healthy", "latency_ms": 50},
    "memory": {"status": "healthy", "usage_percent": 45}
  },
  "timestamp": "2024-01-15T10:30:45Z"
}
```

---

## 12. DESIGN DECISIONS & RATIONALE

### 12.1 Key Design Decisions

#### Decision 1: Custom LiteLLM Provider vs Direct Integration

**Options Considered:**
A. Custom LiteLLM provider (chosen)
B. Modify Data Formulator to call CLI directly
C. HTTP proxy intercepting API calls

**Decision:** A - Custom LiteLLM provider

**Rationale:**
- **Pro:** No modification to Data Formulator codebase (maintainability)
- **Pro:** Maintains abstraction layer (can swap implementations)
- **Pro:** Leverages existing LiteLLM features (retries, error handling)
- **Con:** Requires understanding LiteLLM internals

**Alternative B rejected because:**
- High maintenance burden (must track Data Formulator updates)
- Breaks abstraction (tight coupling to CLI)

**Alternative C rejected because:**
- Higher latency (additional HTTP layer)
- More complex debugging (network layer issues)

#### Decision 2: Process Pool Size (4 workers default)

**Options Considered:**
A. 1 worker (sequential)
B. 2 workers
C. 4 workers (chosen)
D. 8+ workers

**Decision:** C - 4 workers (configurable)

**Rationale:**
- 4 workers = typical CPU core count on dev machines
- Allows 4 concurrent requests without queueing
- Memory footprint reasonable (~8 GB total)
- Diminishing returns beyond 4 (most users have <4 concurrent analyses)

**Configuration:** Expose as environment variable for tuning

#### Decision 3: Stateless vs Stateful Session Management

**Options Considered:**
A. Stateless (reconstruct context each time)
B. Stateful in-memory (chosen)
C. Stateful with persistence (database)

**Decision:** B - Stateful in-memory

**Rationale:**
- **Pro:** Fast access to conversation history
- **Pro:** Preserves dataset context without reloading
- **Pro:** Simple implementation (no database needed)
- **Con:** Lost on restart (acceptable for analysis tool)

**Alternative C rejected because:**
- Added complexity (database setup, migrations)
- Slower (disk I/O on every request)
- Unnecessary (sessions are temporary)

#### Decision 4: Async vs Sync Architecture

**Options Considered:**
A. Fully synchronous (threading)
B. Fully asynchronous (asyncio) (chosen)
C. Hybrid (sync Data Formulator, async CLI)

**Decision:** B - Fully asynchronous

**Rationale:**
- Python asyncio well-suited for I/O-bound workloads
- Data Formulator already uses async (LiteLLM is async)
- Better resource utilization (non-blocking)
- Cleaner code (avoid threading complexity)

#### Decision 5: Fallback Strategy (CLI fails → API)

**Options Considered:**
A. Fail fast (no fallback)
B. Automatic fallback to Anthropic API (chosen)
C. Manual user selection

**Decision:** B - Automatic fallback with circuit breaker

**Rationale:**
- **Pro:** Reliability (users unaffected by CLI issues)
- **Pro:** Graceful degradation (slight cost increase vs total failure)
- **Con:** Complexity (need circuit breaker logic)

**Implementation:** Configurable (can disable fallback for strict cost control)

#### Decision 6: Data Persistence Strategy

**Options Considered:**
A. In-memory only (chosen)
B. Persist to SQLite
C. Persist to PostgreSQL

**Decision:** A - In-memory only

**Rationale:**
- This is an analysis tool, not a data warehouse
- Simplifies architecture (no database management)
- Faster operations (no disk I/O)
- Users can export results if needed

**Future:** Add optional persistence as enhancement (user choice)

### 12.2 Trade-Offs Analysis

#### Trade-Off 1: Latency vs Cost

**Scenario:** Use CLI (slower startup) vs API (faster, costs money)

**Analysis:**
- CLI: +800ms first request, then $0 per request
- API: +0ms, ~$0.01 per request

**Decision:** Optimize CLI with persistent processes (eliminate 800ms)
**Result:** Best of both worlds (low latency, zero cost after subscription)

#### Trade-Off 2: Reliability vs Simplicity

**Scenario:** Add circuit breakers, retries, fallbacks (complex) vs simple fail-fast (brittle)

**Decision:** Choose reliability (accept complexity)

**Rationale:**
- User expectation: tool should "just work"
- Failures frustrate users, reduce adoption
- Complexity contained in well-defined components

#### Trade-Off 3: Memory vs Speed

**Scenario:** Keep all data in memory (fast, high memory) vs persist to disk (slow, low memory)

**Decision:** Keep in memory (fast)

**Mitigation:**
- Enforce dataset size limits (100K rows)
- Implement session timeouts (30 min)
- Aggressive garbage collection

**Rationale:**
- Speed critical for interactive analysis
- Modern machines have sufficient RAM
- Size limits prevent memory exhaustion

#### Trade-Off 4: Feature Completeness vs Time-to-Market

**Scenario:** Build all features (long timeline) vs MVP (faster, limited features)

**Decision:** MVP approach with clear roadmap

**MVP Features:**
- Core: Natural language → visualizations
- Core: Common chart types (bar, line, scatter)
- Core: Basic transformations (filter, aggregate, sort)

**Future Features:**
- Advanced: Custom chart templates
- Advanced: Collaboration/sharing
- Advanced: Persistent storage
- Advanced: More chart types

---

## 13. TECHNOLOGY STACK

### 13.1 Core Technologies

**Programming Languages:**
- Python 3.11+ (Conversation Manager, Custom Provider)
- Python 3.11+ (Data Formulator - existing)
- JavaScript/Node.js 18+ (Claude Code CLI - dependency)

**Frameworks:**
- Flask 3.0+ (Data Formulator backend - existing)
- LiteLLM 1.0+ (Multi-provider LLM abstraction - existing)
- asyncio (Python standard library for async operations)

**Data Processing:**
- Pandas 2.0+ (DataFrame operations)
- Polars (Alternative, faster for large datasets)
- DuckDB (SQL analytics on DataFrames)

**Visualization:**
- Vega-Lite 5.0+ (Declarative visualization grammar)
- Altair 5.0+ (Python API for Vega-Lite)

**CLI:**
- Claude Code CLI (`@anthropic-ai/claude-code`) 1.0+
- subprocess (Python standard library)

### 13.2 Supporting Technologies

**HTTP Client:**
- httpx (Async HTTP client for Python)
- aiohttp (Alternative)

**Configuration:**
- python-dotenv (Environment variable management)
- pydantic (Configuration validation)

**Logging:**
- structlog (Structured logging)
- loguru (Alternative, simpler API)

**Monitoring:**
- prometheus-client (Metrics exposure)
- Grafana (Dashboarding)

**Testing:**
- pytest (Unit and integration tests)
- pytest-asyncio (Async test support)
- pytest-mock (Mocking)

**Code Quality:**
- ruff (Fast Python linter)
- black (Code formatter)
- mypy (Type checking)

**Deployment:**
- Docker (Containerization)
- docker-compose (Multi-container orchestration)
- supervisor (Process management)

### 13.3 Development Tools

**Version Control:** Git + GitHub  
**IDE:** VS Code, PyCharm  
**API Testing:** curl, httpie, Postman  
**Debugging:** pdb, ipdb  
**Profiling:** cProfile, py-spy

### 13.4 Infrastructure Requirements

**Minimum Hardware:**
- CPU: 4 cores (for CLI process pool)
- RAM: 8 GB (4 GB for CLI workers, 2 GB for Data Formulator, 2 GB for OS)
- Disk: 10 GB (for logs, temp files)

**Recommended Hardware:**
- CPU: 8 cores (better concurrency)
- RAM: 16 GB (handle larger datasets)
- Disk: 50 GB SSD (faster I/O)

**Operating System:**
- Linux: Ubuntu 22.04+ (primary)
- macOS: 13.0+ (development)
- Windows: Not supported (Claude Code CLI limitation)

**Network:**
- Localhost only (no external connectivity required)
- Optional: Outbound HTTPS for Anthropic API fallback

---

## 14. INTERFACE SPECIFICATIONS

### 14.1 User Interface (CLI)

**Input Interface:**
```
$ claude-data-formulator

Welcome to Claude Data Formulator!
Type your data analysis requests in natural language.

> Load sales_data.csv

Loading dataset... Done.
Dataset: sales_data.csv
- 5,234 rows
- 8 columns: date, region, product, quantity, price, revenue, cost, profit

What would you like to analyze?

> Show me total revenue by region

Creating visualization... Done.

I've created a bar chart showing total revenue by region:
- West: $2.3M (34%)
- East: $1.9M (28%)
- South: $1.5M (22%)
- North: $1.1M (16%)

The West region generates the highest revenue, 2.1x more than North.

[Chart displayed]

> Filter to just Q4 2024

Filtering data to Q4 2024... Done.

Now showing data from Oct 1 - Dec 31, 2024 (1,023 rows).
The revenue distribution changed:
- East: $580K (32%) - now leading!
- West: $520K (29%)
...

Would you like me to regenerate the visualization with this filtered data?

> Yes

[Updated chart displayed]
```

**Output Interface:**
- Text responses (natural language explanations)
- ASCII art charts (for terminal-only mode)
- HTML reports (saved to file, opened in browser)
- PNG images (exported charts)
- CSV exports (transformed data)

### 14.2 Programmatic Interface (Python API)

**For Advanced Users / Integration:**

```python
from claude_data_formulator import DataFormulatorSession

# Create session
session = DataFormulatorSession()

# Load data
dataset = session.load_data("sales_data.csv")

# Natural language request
result = session.request(
    "Show me revenue trends over time by region"
)

# Access structured results
print(result.explanation)  # Natural language
print(result.visualization.vega_spec)  # Vega-Lite JSON
result.visualization.save("chart.png")  # Export

# Continue conversation
result2 = session.request(
    "Now show just the West region"  # Contextual reference
)
```

### 14.3 Internal Component Interfaces

**Conversation Manager → Data Formulator Client:**
```python
class DataFormulatorClient:
    async def transform(
        self,
        dataset_id: str,
        instruction: str,
        context: Dict[str, Any]
    ) -> TransformResult:
        """
        Execute data transformation.
        
        Args:
            dataset_id: UUID of dataset
            instruction: Natural language transformation instruction
            context: Schema, sample rows, history
            
        Returns:
            TransformResult with code, result dataset, execution time
            
        Raises:
            DataFormulatorAPIError: API call failed
            TransformationError: Generated code failed to execute
        """
```

**CLI Pool Manager → CLI Process:**
```python
class CLIProcess:
    async def execute(
        self,
        prompt: str,
        max_tokens: int,
        timeout: int
    ) -> str:
        """
        Execute completion request on CLI process.
        
        Args:
            prompt: Combined system + user prompt
            max_tokens: Token limit
            timeout: Seconds before timeout
            
        Returns:
            Response text from Claude
            
        Raises:
            CLITimeoutError: Request exceeded timeout
            CLIProcessError: Process crashed or failed
        """
```

---

## 15. STATE MANAGEMENT

### 15.1 State Lifecycle

```
User Starts Session
    ↓
[Create ConversationContext]
    ↓
User Loads Dataset
    ↓
[Store DatasetMetadata in context]
    ↓
User Requests Transformation
    ↓
[Add to transformation history]
    ↓
[Update current dataset reference]
    ↓
User Requests Visualization
    ↓
[Add to active visualizations]
    ↓
30 Minutes Idle
    ↓
[Session Timeout]
    ↓
[Garbage Collect Context & Data]
```

### 15.2 State Storage

**Session State:**
```python
SessionStore = {
    "session-123": ConversationContext(
        session_id="session-123",
        created_at=datetime(...),
        last_active=datetime(...),
        messages=[...],
        current_dataset=DatasetMetadata(...),
        transformation_history=[...],
        active_visualizations=[...]
    ),
    "session-456": ...,
}
```

**Global State (Process-level):**
```python
CLIPoolState = {
    "workers": [CLIProcess(...), CLIProcess(...), ...],
    "request_queue": asyncio.Queue(),
    "total_requests": 12345,
    "total_failures": 23
}
```

### 15.3 State Synchronization

**Challenge:** Maintain consistency between:
- Conversation Manager state (conversation history)
- Data Formulator state (dataset, transformations)
- CLI Pool state (worker availability)

**Strategy:** Event-Driven Updates

```
User Request Received
    ↓
[Update conversation history]
    ↓
[Dispatch to Data Formulator]
    ↓
Transformation Completed
    ↓
[Update transformation history]
    ↓
[Update dataset reference]
    ↓
[Update last_active timestamp]
```

**Consistency Guarantees:**
- Conversation history: Strongly consistent (single writer)
- Dataset state: Eventually consistent (async updates)
- CLI pool state: Eventually consistent (periodic health checks)

---

## 16. ERROR HANDLING STRATEGY

### 16.1 Error Taxonomy

**Error Categories:**

1. **User Errors** (4xx-equivalent)
   - Invalid input format
   - Nonexistent column reference
   - Malformed natural language request
   - **Handling:** Return clear error message with suggestion

2. **System Errors** (5xx-equivalent)
   - CLI process crash
   - Data Formulator unavailable
   - Memory exhaustion
   - **Handling:** Retry, then fail gracefully with apology

3. **External Errors**
   - Claude API unavailable (fallback scenario)
   - Network timeout
   - **Handling:** Automatic fallback or retry

### 16.2 Error Recovery Patterns

**Pattern 1: Retry with Exponential Backoff**
```
Request fails → Wait 1s → Retry
Still fails → Wait 2s → Retry
Still fails → Wait 4s → Retry
Still fails → Give up → Return error to user
```

**Pattern 2: Circuit Breaker**
```
5 consecutive failures → Open circuit
All requests fail fast for 60s (no retry)
After 60s → Half-open (try 1 request)
If success → Close circuit (normal operation)
If failure → Open circuit again
```

**Pattern 3: Fallback**
```
CLI request fails → Check if fallback enabled
If yes → Route to Anthropic API instead
If no → Return error
```

### 16.3 Error Response Format

**User-Facing Error Messages:**
```json
{
  "error": {
    "type": "ColumnNotFoundError",
    "message": "Column 'sales_amount' does not exist in the dataset",
    "details": {
      "requested_column": "sales_amount",
      "available_columns": ["region", "revenue", "date", "product"],
      "suggestion": "Did you mean 'revenue'?"
    },
    "recovery_suggestions": [
      "Check the column names with: 'What columns are in my dataset?'",
      "Try: 'Show me total revenue by region'"
    ],
    "trace_id": "abc-123-def"
  }
}
```

**Internal Error Logging:**
```json
{
  "timestamp": "2024-01-15T10:30:45Z",
  "level": "ERROR",
  "error_type": "CLIProcessCrash",
  "component": "cli_pool_manager",
  "session_id": "session-123",
  "trace_id": "abc-123-def",
  "message": "CLI worker process crashed during execution",
  "stack_trace": "...",
  "context": {
    "worker_id": "worker-2",
    "request_id": "req-456",
    "uptime_seconds": 3245
  },
  "recovery_action": "Spawning replacement worker"
}
```

---

## 17. SCALABILITY CONSIDERATIONS

### 17.1 Vertical Scaling (Scale Up)

**Current Limits (4-core machine):**
- 4 concurrent users
- 120 requests/hour
- 100K row datasets

**Scaled Up (16-core machine):**
- Increase CLI pool to 16 workers
- 16 concurrent users
- 480 requests/hour
- 500K row datasets (more memory)

**Bottlenecks:**
- CPU: CLI inference (increase workers)
- Memory: Large datasets (increase RAM or enforce stricter limits)
- Disk I/O: Logs (use faster SSD or reduce log verbosity)

### 17.2 Horizontal Scaling (Scale Out)

**Challenge:** Session state is in-memory (not shared across instances)

**Solution 1: Sticky Sessions**
- Load balancer routes user to same instance (by session ID)
- Session state remains on that instance
- **Con:** Uneven load distribution if users cluster

**Solution 2: Shared Session Store (Redis)**
- Store session state in Redis (shared memory)
- All instances can access any session
- **Pro:** Perfect load distribution
- **Con:** Added complexity, latency overhead

**Recommendation:** Start with sticky sessions, migrate to Redis if needed

### 17.3 Data Formulator Scaling

**Current:** Single Data Formulator instance

**Scaled:** Multiple instances behind load balancer

**Considerations:**
- Stateless API (each request independent) → Easy to scale
- Dataset storage in-memory → Need sticky sessions OR shared storage
- Transformation history → Store in shared database (PostgreSQL)

### 17.4 Claude CLI Scaling

**Constraint:** CLI processes are local (can't distribute across machines)

**Mitigation:**
- Increase pool size on larger machines
- Use more powerful machines (faster CPUs)
- Alternative: Deploy multiple conversation manager instances, each with own CLI pool

---

## 18. FUTURE ARCHITECTURE EVOLUTION

### 18.1 Planned Enhancements

**Phase 1 (Next 3 months):**
- Add support for Excel, JSON, Parquet formats
- Implement caching for repeated visualizations
- Add more chart types (box plot, violin, heatmap)

**Phase 2 (3-6 months):**
- Multi-user authentication and authorization
- Persistent storage option (user choice)
- Collaboration features (shared datasets, comments)

**Phase 3 (6-12 months):**
- Advanced analytics (statistical tests, ML integration)
- Custom visualization templates
- API for programmatic access
- Streaming data support

### 18.2 Architectural Improvements

**Microservices Migration:**
- Current: Monolithic (conversation manager + CLI pool + client)
- Future: Separate services (orchestrator, CLI pool, cache)
- **Benefit:** Independent scaling, fault isolation

**Event-Driven Architecture:**
- Current: Request-response (synchronous)
- Future: Event bus (Kafka/RabbitMQ) for async operations
- **Benefit:** Better handling of long-running transformations

**API Gateway:**
- Current: Direct connections
- Future: Kong/Traefik for routing, rate limiting, auth
- **Benefit:** Centralized cross-cutting concerns

### 18.3 Technology Evolution

**Python 3.13+ (when released):**
- JIT compilation → Faster execution
- Better asyncio performance

**Claude Code Max v2 (hypothetical):**
- Native API endpoint (no subprocess needed)
- Streaming support
- Better context management

**Data Formulator v3:**
- Real-time collaboration
- Richer visualization library
- Integrated ML features

---

## APPENDIX A: GLOSSARY

**CLI Pool:** Collection of persistent Claude Code CLI processes maintained for reuse

**Conversation Context:** State object containing full conversation history and dataset metadata

**Data Formulator:** Microsoft's AI-powered data visualization tool (the backend we're integrating with)

**Intent Object:** Structured representation of user's natural language request

**LiteLLM:** Python library providing unified interface to multiple LLM providers

**Process Pool:** Design pattern for managing collection of worker processes

**Session:** Period of user interaction, from first request to timeout/exit

**Thread (Data Formulator):** Sequence of transformations forming an analysis path

**Vega-Lite:** Declarative JSON specification for visualizations

---

## APPENDIX B: DECISION LOG

| Date | Decision | Rationale | Impact |
|------|----------|-----------|---------|
| 2024-11-12 | Use custom LiteLLM provider | Zero changes to Data Formulator | High maintainability |
| 2024-11-12 | Default 4 CLI workers | Balance concurrency vs resources | Good performance/cost ratio |
| 2024-11-12 | In-memory state only | Simplicity, analysis tool nature | Fast, but no persistence |
| 2024-11-12 | Async architecture | Better resource utilization | Higher complexity, better performance |
| 2024-11-12 | Automatic fallback to API | Reliability over cost control | Higher cost, better UX |

---

## APPENDIX C: ARCHITECTURE REVIEW CHECKLIST

- [ ] All components have clearly defined responsibilities
- [ ] Interfaces are well-specified with input/output contracts
- [ ] Failure modes identified with recovery strategies
- [ ] Performance targets defined with optimization strategies
- [ ] Security threats identified with mitigations
- [ ] Monitoring and observability designed in
- [ ] Scalability constraints documented
- [ ] Technology choices justified
- [ ] Trade-offs explicitly stated
- [ ] Future evolution path considered

---

**Document Status:** Complete  
**Review Status:** Pending  
**Approved By:** [Pending]  
**Next Review:** [After implementation]

---

**Total Pages:** 57 (comprehensive technical architecture)
