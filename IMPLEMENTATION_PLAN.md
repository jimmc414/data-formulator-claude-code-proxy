# IMPLEMENTATION PLAN: Claude Code as Data Formulator Proxy

## Project Status Dashboard

**Project Name**: Claude Code as Data Formulator Proxy
**Start Date**: 2025-11-12
**Current Phase**: Phase 1 - Environment & Infrastructure Setup
**Overall Progress**: 11% (11/96 tasks complete)
**Status**: 🟢 In Progress - Phase 1 Started (3/11 tasks complete)

### Phase Summary
| Phase | Name | Status | Progress | Est. Duration |
|-------|------|--------|----------|---------------|
| 0 | Input Synthesis & Planning | ✅ Complete | 8/8 (100%) | 3 days |
| 1 | Environment & Infrastructure Setup | 🟢 In Progress | 3/11 (27%) | 5 days |
| 2 | CLI Process Pool Implementation | ⬜ Not Started | 0/15 (0%) | 7 days |
| 3 | Custom LiteLLM Provider | ⬜ Not Started | 0/14 (0%) | 7 days |
| 4 | Data Formulator Client | ⬜ Not Started | 0/10 (0%) | 5 days |
| 5 | Conversation Manager Core | ⬜ Not Started | 0/16 (0%) | 8 days |
| 6 | Integration & Testing | ⬜ Not Started | 0/12 (0%) | 7 days |
| 7 | Error Handling & Resilience | ⬜ Not Started | 0/9 (0%) | 5 days |

---

## Input Documents Available

⚠️ **Note**: Only 3 of 5 expected input documents are available:
- ✓ `requirements.md` - Comprehensive requirements specification (251 requirements)
- ✓ `architecture.md` - Detailed system architecture design
- ✓ `implementation.md` - Implementation guide with code samples
- ✗ `objective.md` - **MISSING** - High-level project objectives
- ✗ `R&D.md` - **MISSING** - Research and discovery notes

**Impact**: Phase 0 will focus on synthesizing available documents. Missing documents should be created if needed for clarity.

---

## PHASE 0: Input Synthesis & Planning

**Purpose**: Analyze available input documents and create planning artifacts before implementation

**Status**: ✅ Complete | **Progress**: 8/8 tasks (100%) | **Duration**: 1 day (actual)
**Completion Date**: 2025-11-12

### Tasks

- [x] **Task 0.1**: Document Input Analysis ✅
  - Read and analyze `requirements.md` (251 requirements across 17 categories)
  - Read and analyze `architecture.md` (comprehensive technical design)
  - Read and analyze `implementation.md` (phase-by-phase implementation guide)
  - Identify any gaps or ambiguities in available documents
  - **Deliverable**: `docs/input_analysis.md` (13 pages)

- [x] **Task 0.2**: Requirements Traceability Matrix ✅
  - Map requirements to architecture components
  - Identify which requirements are addressed in each implementation phase
  - Flag any requirements not covered in implementation guide
  - **Deliverable**: `docs/requirements_traceability.md` (100% coverage - 255 reqs mapped)

- [x] **Task 0.3**: Risk Assessment ✅
  - Identify technical risks (e.g., CLI process stability, performance bottlenecks)
  - Identify integration risks (Data Formulator dependency, LiteLLM compatibility)
  - Define mitigation strategies for each risk
  - Prioritize risks by severity and likelihood
  - **Deliverable**: `docs/risk_assessment.md` (24 risks identified, all mitigated)

- [x] **Task 0.4**: Domain Model ✅
  - Extract key entities and relationships from architecture
  - Define core abstractions (CLIProcess, ConversationContext, Intent, etc.)
  - Create domain model diagram
  - **Deliverable**: `docs/domain_model.md` (13 entities, 4 bounded contexts)

- [x] **Task 0.5**: Technology Stack Validation ✅
  - Verify all required dependencies are available
  - Check compatibility matrix (Python 3.11+, Node.js 18+, etc.)
  - Identify any version conflicts or deprecated dependencies
  - **Deliverable**: `docs/tech_stack_validation.md` (32 deps validated, 0 conflicts)

- [x] **Task 0.6**: Testing Strategy ✅
  - Define unit test approach (target 80%+ coverage)
  - Define integration test scenarios
  - Define performance test criteria (latency, throughput, concurrency)
  - Plan test data and fixtures
  - **Deliverable**: `docs/testing_strategy.md` (5-level pyramid, all TEST-* reqs addressed)

- [x] **Task 0.7**: Deployment Plan ✅
  - Define deployment models (dev, staging, production)
  - Plan configuration management strategy
  - Define monitoring and observability setup
  - **Deliverable**: `docs/deployment_plan.md` (3 deployment models, Docker support)

- [x] **Task 0.8**: Final Implementation Plan Refinement ✅
  - Review and adjust phase breakdown based on analysis
  - Validate task estimates and dependencies
  - Identify any additional phases or tasks needed
  - **Deliverable**: Updated `IMPLEMENTATION_PLAN.md` (No changes needed - plan validated)

**Verification**:
```bash
# Check all planning documents exist
ls docs/input_analysis.md
ls docs/requirements_traceability.md
ls docs/risk_assessment.md
ls docs/domain_model.md
ls docs/tech_stack_validation.md
ls docs/testing_strategy.md
ls docs/deployment_plan.md
```

**Completion Criteria**:
- All 7 planning documents created and reviewed ✅
- No blocking issues identified or all have mitigation plans ✅
- Implementation plan refined and validated ✅

**Phase 0 Refinements & Findings**:

1. **Requirements Coverage**: 100% (255/255 requirements mapped to phases)
   - No unmapped requirements identified
   - Phase distribution validated and balanced

2. **Risk Mitigation**: 24 risks identified, all with mitigation strategies
   - 3 Critical (P0) risks: CLI stability, intent parsing, DF compatibility
   - All P0 risks have comprehensive mitigation plans
   - Risk monitoring plan defined

3. **Technology Stack**: All 32 dependencies validated
   - No version conflicts detected
   - All packages support Python 3.11+
   - Async/await fully supported across stack

4. **Domain Model**: 13 entities across 4 bounded contexts
   - Clear aggregate boundaries defined
   - Entity lifecycles documented
   - Domain invariants specified

5. **Testing Strategy**: Comprehensive 5-level approach
   - 80%+ coverage target defined
   - Performance, integration, acceptance tests planned
   - Test data generation strategy ready

6. **Deployment**: 3 models defined (dev, multi-user, production)
   - Development setup <30 minutes
   - Docker Compose support included
   - Monitoring with Prometheus + Grafana

7. **Plan Adjustments**: None required
   - Current 8-phase plan validated
   - Task estimates remain accurate
   - No additional phases needed
   - Dependencies properly sequenced

**Ready to Proceed**: Phase 1 implementation can begin immediately with confidence.

---

## PHASE 1: Environment & Infrastructure Setup

**Purpose**: Set up development environment, project structure, and core infrastructure

**Status**: 🟢 In Progress | **Progress**: 3/11 tasks (27%) | **Started**: 2025-11-12
**Checkpoint**: `docs/PHASE_1_CHECKPOINT_2025-11-12.md` (mid-phase compaction)

**Dependencies**: Phase 0 complete

### Tasks

- [x] **Task 1.1**: System Prerequisites Installation ✅
  - Install Python 3.11+ with pip
  - Install Node.js 18+ with npm
  - Install Claude Code CLI (`npm install -g @anthropic-ai/claude-code`)
  - Verify Claude authentication (`claude auth`)
  - **Verification**: `python --version && node --version && claude --version`
  - **Completed**: 2025-11-12
  - **Deliverable**: `docs/system_requirements.md`

- [x] **Task 1.2**: Data Formulator Setup ✅
  - Clone Data Formulator repository
  - Create Python virtual environment (Python 3.12 conda env)
  - Install Data Formulator dependencies
  - Configure API keys (set `ANTHROPIC_ENABLED=true`)
  - Start Data Formulator backend and verify health
  - **Verification**: `curl http://localhost:5000/api/hello`
  - **Completed**: 2025-11-12
  - **Deliverable**: `docs/data_formulator_setup.md`
  - **Note**: Created separate Python 3.12 conda environment due to version requirement

- [x] **Task 1.3**: Project Structure Creation ✅
  - Create directory structure per `implementation.md`
  - Initialize Git repository
  - Create `.gitignore` with appropriate exclusions
  - Create README.md with project overview
  - **Deliverable**: Complete project skeleton
  - **Completed**: 2025-11-12
  - **Git Commit**: a6cd10a (Initial project structure - 80 files)

- [ ] **Task 1.4**: Dependency Management Setup
  - Create `requirements.txt` with all Python dependencies
  - Create `requirements-dev.txt` for development tools
  - Create `package.json` if any Node.js dependencies needed
  - Test dependency installation in clean environment
  - **Verification**: `pip install -r requirements.txt` succeeds

- [ ] **Task 1.5**: Configuration Management Implementation
  - Implement `src/utils/config.py` with Pydantic models
  - Create `config/config.yaml` template
  - Create `.env.example` with all environment variables
  - Implement config loading from YAML and environment
  - Write unit tests for config validation
  - **Deliverable**: `src/utils/config.py`, `config/config.yaml`

- [ ] **Task 1.6**: Structured Logging Setup
  - Implement `src/utils/logging.py` using structlog
  - Configure JSON and console log formats
  - Set up log rotation and file handling
  - Create logs/ directory with appropriate permissions
  - Write tests for log formatting
  - **Deliverable**: `src/utils/logging.py`

- [ ] **Task 1.7**: Custom Exception Classes
  - Implement `src/utils/errors.py` with exception hierarchy
  - Define all custom exceptions per architecture
  - Add docstrings explaining when to use each exception
  - **Deliverable**: `src/utils/errors.py`

- [ ] **Task 1.8**: Testing Framework Setup
  - Configure pytest with pytest.ini
  - Set up pytest-asyncio for async tests
  - Configure pytest-cov for coverage reporting
  - Create test fixtures directory
  - **Deliverable**: `pytest.ini`, `tests/conftest.py`

- [ ] **Task 1.9**: Code Quality Tools Setup
  - Configure ruff for linting
  - Configure black for code formatting
  - Configure mypy for type checking
  - Create pre-commit hooks (optional)
  - **Deliverable**: `pyproject.toml` with tool configs

- [ ] **Task 1.10**: Monitoring Setup
  - Implement Prometheus metrics endpoint skeleton
  - Define core metrics to track
  - Set up health check endpoint
  - **Deliverable**: `src/monitoring/` module

- [ ] **Task 1.11**: Documentation Structure
  - Create docs/ directory structure
  - Set up API documentation template
  - Create developer getting started guide
  - **Deliverable**: `docs/` structure with README

- [ ] **Task 1.12**: CI/CD Pipeline (Optional)
  - Create GitHub Actions workflow for tests
  - Set up automatic linting and type checking
  - Configure coverage reporting
  - **Deliverable**: `.github/workflows/test.yml`

**Verification**:
```bash
# All core infrastructure works
python -c "from src.utils import config, logging, errors; print('Imports OK')"
pytest tests/test_config.py -v
pytest tests/test_logging.py -v
```

**Completion Criteria**:
- Development environment fully functional
- All infrastructure code has unit tests
- Code quality tools integrated
- Project can be cloned and set up by another developer in <30 minutes

---

## PHASE 2: CLI Process Pool Implementation

**Purpose**: Implement the Claude Code CLI process pool manager for efficient LLM inference

**Status**: ⬜ Not Started | **Progress**: 0/15 tasks (0%) | **Duration**: 7 days

**Dependencies**: Phase 1 complete

### Tasks

- [ ] **Task 2.1**: CLIProcess Class - Basic Structure
  - Implement `src/cli_pool/process.py` basic structure
  - Add initialization with model, timeout, max_tokens parameters
  - Add status tracking (uninitialized, ready, busy, failed)
  - Add process statistics (requests, failures, uptime)
  - **Deliverable**: `CLIProcess` class skeleton

- [ ] **Task 2.2**: CLIProcess - Subprocess Management
  - Implement `start()` method to spawn Claude CLI subprocess
  - Configure stdin/stdout pipes for communication
  - Implement health check ping on startup
  - Add error handling for spawn failures
  - **Requirement**: REQ-CLI-001, REQ-CLI-002

- [ ] **Task 2.3**: CLIProcess - Request Execution
  - Implement `execute()` method for prompt completion
  - Implement stdin/stdout protocol with delimiters
  - Add timeout handling with asyncio.wait_for
  - Track request metrics (count, timing)
  - **Requirement**: REQ-CLI-009

- [ ] **Task 2.4**: CLIProcess - Health Monitoring
  - Implement `health_check()` method
  - Detect process crashes (poll() check)
  - Handle timeout in health check
  - Update status based on health check result
  - **Requirement**: REQ-CLI-010

- [ ] **Task 2.5**: CLIProcess - Graceful Shutdown
  - Implement `terminate()` method
  - Send SIGTERM and wait for exit
  - Fallback to SIGKILL if needed
  - Clean up resources (pipes, handles)

- [ ] **Task 2.6**: CLIProcess Unit Tests
  - Test process startup and initialization
  - Test successful request execution
  - Test timeout handling
  - Test health check scenarios
  - Test graceful and forced shutdown
  - **Target**: 90%+ coverage

- [ ] **Task 2.7**: CLIPoolManager Class - Initialization
  - Implement `src/cli_pool/manager.py` basic structure
  - Initialize process pool list
  - Create async request queue (max 20)
  - Load configuration from config
  - **Deliverable**: `CLIPoolManager` class skeleton

- [ ] **Task 2.8**: CLIPoolManager - Pool Lifecycle
  - Implement `start()` to spawn all workers
  - Wait for all workers to be ready
  - Implement `shutdown()` to terminate all workers
  - Handle partial startup failures
  - **Requirement**: REQ-CLI-002, REQ-CLI-003

- [ ] **Task 2.9**: CLIPoolManager - Request Routing
  - Implement `execute_request()` for request routing
  - Use round-robin load balancing
  - Queue requests when all workers busy
  - Return errors when queue full (HTTP 503)
  - **Requirement**: REQ-THRU-003, REQ-THRU-004, REQ-THRU-005

- [ ] **Task 2.10**: CLIPoolManager - Health Monitoring
  - Implement background health check task
  - Run health checks every 60 seconds
  - Restart failed workers automatically
  - Track worker failure rate
  - **Requirement**: REQ-CLI-007, REQ-CLI-010

- [ ] **Task 2.11**: CLIPoolManager - Failure Recovery
  - Implement worker restart on failure
  - Spawn replacement worker
  - Add to pool when ready
  - Log all restart events
  - **Requirement**: REQ-FAULT-001

- [ ] **Task 2.12**: CLIPoolManager - Metrics
  - Track pool utilization metrics
  - Track queue depth over time
  - Track request throughput
  - Expose metrics via Prometheus
  - **Requirement**: REQ-MON-001

- [ ] **Task 2.13**: CLIPoolManager Unit Tests
  - Test pool initialization
  - Test request routing and queuing
  - Test worker failure and restart
  - Test health monitoring
  - Test graceful shutdown
  - **Target**: 85%+ coverage

- [ ] **Task 2.14**: Integration Test - CLI Pool End-to-End
  - Test full pool lifecycle (start, execute, shutdown)
  - Test concurrent requests (4+ simultaneous)
  - Test worker failure recovery
  - Test queue overflow behavior
  - **Requirement**: REQ-TEST-004

- [ ] **Task 2.15**: Performance Test - CLI Pool
  - Measure request latency (p50, p95, p99)
  - Test throughput (requests per hour)
  - Test with sustained load (100+ requests)
  - Verify meets performance requirements
  - **Requirement**: REQ-PERF-001, REQ-PERF-002, REQ-THRU-002

**Verification**:
```bash
# CLI pool can start and handle requests
python -c "
from src.cli_pool.manager import CLIPoolManager
from src.utils.config import get_config
import asyncio

async def test():
    config = get_config()
    pool = CLIPoolManager(config.cli_pool)
    await pool.start()
    response = await pool.execute_request('Hello, Claude!')
    print(f'Response: {response[:50]}...')
    await pool.shutdown()

asyncio.run(test())
"

# All tests pass
pytest tests/test_cli_pool.py -v --cov=src/cli_pool
```

**Completion Criteria**:
- CLI pool can spawn and manage 4 workers
- Pool can handle concurrent requests without crashes
- Failed workers restart automatically
- All performance targets met (p95 latency <5s)
- Test coverage >85%

---

## PHASE 3: Custom LiteLLM Provider

**Purpose**: Implement custom LiteLLM provider to integrate CLI pool with Data Formulator

**Status**: ⬜ Not Started | **Progress**: 0/14 tasks (0%) | **Duration**: 7 days

**Dependencies**: Phase 2 complete

### Tasks

- [ ] **Task 3.1**: LiteLLM Provider Interface Study
  - Study LiteLLM provider interface requirements
  - Understand `completion()` and `acompletion()` methods
  - Study `ModelResponse` format
  - Review other providers for examples
  - **Deliverable**: Design notes

- [ ] **Task 3.2**: Request Translator - LiteLLM to CLI
  - Implement `src/provider/translator.py`
  - Translate LiteLLM message format to CLI prompt format
  - Handle system, user, assistant roles
  - Concatenate multi-turn conversations
  - **Requirement**: REQ-LITE-006

- [ ] **Task 3.3**: Response Translator - CLI to LiteLLM
  - Translate CLI text response to ModelResponse
  - Estimate token counts (4 chars ≈ 1 token)
  - Generate proper response IDs and metadata
  - Handle finish_reason mapping
  - **Requirement**: REQ-LITE-007

- [ ] **Task 3.4**: Translator Unit Tests
  - Test message format conversion
  - Test multi-turn conversations
  - Test edge cases (empty messages, long prompts)
  - Test token estimation accuracy
  - **Target**: 90%+ coverage

- [ ] **Task 3.5**: CustomLiteLLMProvider Class - Structure
  - Implement `src/provider/litellm_provider.py`
  - Define provider registration method
  - Implement model routing logic (`claude-cli/*`)
  - Add configuration for fallback
  - **Deliverable**: Provider class skeleton

- [ ] **Task 3.6**: Provider - Async Completion Method
  - Implement `acompletion()` method
  - Route to CLI pool or fallback API
  - Translate request format
  - Execute on CLI pool
  - Translate response format
  - **Requirement**: REQ-LITE-005, REQ-LITE-004

- [ ] **Task 3.7**: Provider - Error Handling
  - Handle CLI pool errors gracefully
  - Implement retry logic (up to 2 retries)
  - Add exponential backoff
  - Log all errors with context
  - **Requirement**: REQ-ERR-002

- [ ] **Task 3.8**: Provider - Circuit Breaker Pattern
  - Implement circuit breaker for CLI pool failures
  - Track failure rate (5 failures → open)
  - Automatic fallback to Anthropic API when open
  - Reset after 60 seconds (half-open)
  - **Requirement**: REQ-FAULT-003

- [ ] **Task 3.9**: Provider - Context Preservation
  - Maintain conversation history across calls
  - Support multi-message conversations
  - Handle context window limits
  - **Requirement**: REQ-LITE-008, REQ-LITE-009

- [ ] **Task 3.10**: Provider - Metrics and Logging
  - Track request latency
  - Track success/failure rate
  - Track circuit breaker state
  - Log all API calls (without sensitive data)
  - **Requirement**: REQ-LOG-002, REQ-MON-001

- [ ] **Task 3.11**: Provider Registration with LiteLLM
  - Register custom provider with LiteLLM
  - Configure model prefix routing
  - Test with Data Formulator's LiteLLM calls
  - **Requirement**: REQ-LITE-003

- [ ] **Task 3.12**: Provider Unit Tests
  - Test completion method
  - Test request/response translation
  - Test error handling and retries
  - Test circuit breaker logic
  - Test fallback to API
  - **Target**: 85%+ coverage

- [ ] **Task 3.13**: Integration Test - Provider with CLI Pool
  - Test end-to-end request flow
  - Test with Data Formulator LiteLLM calls
  - Test circuit breaker activation
  - Test fallback behavior
  - **Requirement**: REQ-TEST-004

- [ ] **Task 3.14**: Integration Test - Provider with Data Formulator
  - Test actual Data Formulator API calls
  - Verify LiteLLM routing works
  - Test transformation requests
  - Test visualization requests
  - **Requirement**: REQ-LITE-002, REQ-LITE-010

**Verification**:
```bash
# Provider can handle requests
python -c "
import asyncio
from src.provider.litellm_provider import CustomLiteLLMProvider
from src.utils.config import get_config

async def test():
    config = get_config()
    provider = CustomLiteLLMProvider(config)
    await provider.start()
    
    response = await provider.acompletion(
        model='claude-cli/claude-sonnet-4-20250514',
        messages=[{'role': 'user', 'content': 'Hello!'}],
        max_tokens=100
    )
    print(f'Response: {response.choices[0].message.content[:50]}...')
    
    await provider.shutdown()

asyncio.run(test())
"

# All tests pass
pytest tests/test_provider.py -v --cov=src/provider
```

**Completion Criteria**:
- Provider successfully registered with LiteLLM
- Requests route correctly to CLI pool
- Circuit breaker prevents cascading failures
- Fallback to API works when CLI unavailable
- Test coverage >85%

---

## PHASE 4: Data Formulator Client

**Purpose**: Implement client for communicating with Data Formulator backend API

**Status**: ⬜ Not Started | **Progress**: 0/10 tasks (0%) | **Duration**: 5 days

**Dependencies**: Phase 1 complete (can be done in parallel with Phase 2-3)

### Tasks

- [ ] **Task 4.1**: Data Formulator API Study
  - Review Data Formulator API documentation
  - Test all endpoints manually (curl/Postman)
  - Document request/response formats
  - Identify error codes and meanings
  - **Deliverable**: API reference notes

- [ ] **Task 4.2**: DataFormulatorClient Class - Structure
  - Implement `src/client/data_formulator.py`
  - Initialize httpx async client with connection pooling
  - Load configuration (base URL, timeout, retries)
  - **Deliverable**: Client class skeleton

- [ ] **Task 4.3**: Client - Data Loading Methods
  - Implement `load_data()` for CSV upload
  - Implement `get_schema()` to retrieve dataset schema
  - Implement `get_sample()` to get sample rows
  - Add proper error handling
  - **Requirement**: REQ-DF-006, REQ-DF-002

- [ ] **Task 4.4**: Client - Transformation Methods
  - Implement `transform()` for data transformations
  - Build request payload with instruction and context
  - Parse transformation response
  - Handle execution errors
  - **Requirement**: REQ-DF-002

- [ ] **Task 4.5**: Client - Visualization Methods
  - Implement `visualize()` for chart generation
  - Build chart spec from parameters
  - Parse visualization response
  - Handle rendering errors
  - **Requirement**: REQ-DF-002

- [ ] **Task 4.6**: Client - Thread Management Methods
  - Implement `create_branch()` for thread branching
  - Implement `get_history()` to retrieve transformation history
  - Support thread state tracking
  - **Requirement**: REQ-DF-002

- [ ] **Task 4.7**: Client - Error Handling
  - Implement retry logic with exponential backoff
  - Handle network errors (connection, timeout)
  - Handle API errors (4xx, 5xx)
  - Provide user-friendly error messages
  - **Requirement**: REQ-ERR-001, REQ-ERR-002, REQ-ERR-003, REQ-DF-005

- [ ] **Task 4.8**: Client - Health Check
  - Implement `health_check()` method
  - Verify Data Formulator availability
  - Return health status details
  - **Requirement**: REQ-DF-004

- [ ] **Task 4.9**: Client Unit Tests
  - Test all API methods with mocked responses
  - Test error handling scenarios
  - Test retry logic
  - Test connection pooling
  - **Target**: 85%+ coverage

- [ ] **Task 4.10**: Integration Test - Client with Data Formulator
  - Test against running Data Formulator instance
  - Test full workflow (load, transform, visualize)
  - Test error scenarios (invalid data, etc.)
  - Test concurrent requests
  - **Requirement**: REQ-TEST-004

**Verification**:
```bash
# Start Data Formulator backend first
# python -m data_formulator.app

# Test client
python -c "
import asyncio
from src/client.data_formulator import DataFormulatorClient
from src.utils.config import get_config

async def test():
    config = get_config()
    client = DataFormulatorClient(config.data_formulator)
    
    # Health check
    health = await client.health_check()
    print(f'Health: {health}')
    
    await client.close()

asyncio.run(test())
"

# All tests pass
pytest tests/test_client.py -v --cov=src/client
```

**Completion Criteria**:
- Client can communicate with Data Formulator API
- All API endpoints covered
- Error handling robust
- Retry logic works correctly
- Test coverage >85%

---

## PHASE 5: Conversation Manager Core

**Purpose**: Implement conversation orchestration and natural language understanding

**Status**: ⬜ Not Started | **Progress**: 0/16 tasks (0%) | **Duration**: 8 days

**Dependencies**: Phase 2, 3, 4 complete

### Tasks

- [ ] **Task 5.1**: ConversationContext Data Model
  - Implement `src/conversation/context.py`
  - Define ConversationContext class with Pydantic
  - Define DatasetMetadata, Message, TransformationHistory
  - Implement context serialization
  - **Deliverable**: Context data models

- [ ] **Task 5.2**: Context Manager - Session Management
  - Implement session creation and tracking
  - Implement session timeout (30 min idle)
  - Implement context storage (in-memory dict)
  - Add session cleanup on timeout
  - **Requirement**: REQ-CTX-001, REQ-CTX-002

- [ ] **Task 5.3**: Context Manager - History Management
  - Implement conversation history tracking
  - Implement context window management (20 messages)
  - Implement history summarization when limit reached
  - Preserve critical information (schema, transformations)
  - **Requirement**: REQ-CTX-006, REQ-CTX-007, REQ-CTX-008

- [ ] **Task 5.4**: Context Manager - State Tracking
  - Track current dataset and schema
  - Track applied transformations
  - Track active visualizations
  - Support backtracking and branching
  - **Requirement**: REQ-CTX-003, REQ-CTX-004, REQ-CTX-005

- [ ] **Task 5.5**: Intent Parser - Structure
  - Implement `src/conversation/intent_parser.py`
  - Define IntentObject data model
  - Define intent types (visualize, transform, filter, explore, modify)
  - **Deliverable**: Intent parser skeleton

- [ ] **Task 5.6**: Intent Parser - Field Extraction
  - Extract target fields from natural language
  - Extract chart types
  - Extract filters and conditions
  - Extract aggregation functions
  - **Requirement**: REQ-INTENT-001

- [ ] **Task 5.7**: Intent Parser - Chart Type Inference
  - Infer chart type from data characteristics
  - Time-series → line chart
  - Categories → bar chart
  - Correlation → scatter plot
  - Distribution → histogram
  - **Requirement**: REQ-INTENT-002

- [ ] **Task 5.8**: Intent Parser - Aggregation Selection
  - Infer aggregation functions
  - Numeric data → sum, mean, median
  - Categorical → count, mode
  - Time-series → temporal granularity
  - **Requirement**: REQ-INTENT-003

- [ ] **Task 5.9**: Intent Parser - Context Resolution
  - Resolve pronouns ("it", "that", "the previous")
  - Reference previous visualizations
  - Handle iterative refinement
  - **Requirement**: REQ-NL-004, REQ-NL-005

- [ ] **Task 5.10**: Operation Generator
  - Implement `src/conversation/operation_generator.py`
  - Generate Data Formulator API requests from intent
  - Validate requested columns exist
  - Generate pandas/polars transformation code
  - **Requirement**: REQ-GEN-001, REQ-GEN-002, REQ-GEN-004

- [ ] **Task 5.11**: Response Interpreter
  - Implement `src/conversation/interpreter.py`
  - Extract insights from results (trends, outliers)
  - Generate natural language explanations
  - Quantify findings with specific numbers
  - Suggest follow-up analyses
  - **Requirement**: REQ-INTERP-001, REQ-INTERP-002, REQ-INTERP-003, REQ-INTERP-004, REQ-INTERP-005

- [ ] **Task 5.12**: ConversationManager - Main Orchestrator
  - Implement `src/conversation/manager.py`
  - Coordinate all conversation components
  - Handle user requests end-to-end
  - Manage session lifecycle
  - **Deliverable**: Main conversation manager

- [ ] **Task 5.13**: ConversationManager - Request Flow
  - Parse user input to intent
  - Generate operations from intent
  - Execute via Data Formulator client
  - Interpret and format results
  - Update conversation context
  - **Requirement**: REQ-NL-002

- [ ] **Task 5.14**: Conversation Manager Unit Tests
  - Test context management
  - Test intent parsing
  - Test operation generation
  - Test response interpretation
  - **Target**: 80%+ coverage

- [ ] **Task 5.15**: Integration Test - Full Conversation Flow
  - Test multi-turn conversation
  - Test context preservation across turns
  - Test pronoun resolution
  - Test iterative refinement
  - **Requirement**: REQ-TEST-004

- [ ] **Task 5.16**: Acceptance Test - User Scenarios
  - Test: Load CSV and visualize
  - Test: Filter and regenerate
  - Test: Change chart type
  - Test: Multi-step analysis
  - **Requirement**: REQ-ACCEPT-001, REQ-ACCEPT-002, REQ-ACCEPT-003, REQ-ACCEPT-004

**Verification**:
```bash
# Test conversation manager
python -c "
import asyncio
from src.conversation.manager import ConversationManager
from src.utils.config import get_config

async def test():
    config = get_config()
    manager = ConversationManager(config)
    await manager.start()
    
    # Simulate conversation
    response1 = await manager.handle_request(
        'Load sales_data.csv',
        session_id='test-session'
    )
    print(f'Response 1: {response1[:100]}...')
    
    response2 = await manager.handle_request(
        'Show me revenue by region',
        session_id='test-session'
    )
    print(f'Response 2: {response2[:100]}...')
    
    await manager.shutdown()

asyncio.run(test())
"

# All tests pass
pytest tests/test_conversation.py -v --cov=src/conversation
```

**Completion Criteria**:
- Conversation manager handles multi-turn conversations
- Intent parsing accuracy >85%
- Context preserved correctly across turns
- Natural language understanding works for common requests
- Test coverage >80%

---

## PHASE 6: Integration & Testing

**Purpose**: Integrate all components and conduct comprehensive testing

**Status**: ⬜ Not Started | **Progress**: 0/12 tasks (0%) | **Duration**: 7 days

**Dependencies**: Phase 5 complete

### Tasks

- [ ] **Task 6.1**: Main Entry Point Implementation
  - Implement `src/main.py` application entry point
  - Initialize all components in correct order
  - Handle startup errors gracefully
  - Implement graceful shutdown
  - **Deliverable**: Complete application

- [ ] **Task 6.2**: CLI Interface Implementation
  - Implement command-line interface for user interaction
  - Support stdin/stdout for prompts and responses
  - Add color formatting for terminal output
  - Handle Ctrl+C gracefully
  - **Requirement**: REQ-NL-001

- [ ] **Task 6.3**: End-to-End Integration Test Suite
  - Test complete workflow: start → request → response → shutdown
  - Test with multiple users (concurrent sessions)
  - Test with various data types (CSV, Excel if supported)
  - Test error recovery scenarios
  - **Requirement**: REQ-TEST-004

- [ ] **Task 6.4**: Performance Testing
  - Measure request latency (p50, p95, p99)
  - Test throughput (requests/hour)
  - Test concurrent users (4+ simultaneous)
  - Test with large datasets (100K rows)
  - **Requirement**: REQ-TEST-007, REQ-TEST-008, REQ-PERF-001, REQ-PERF-002, REQ-PERF-003

- [ ] **Task 6.5**: Load Testing
  - Sustained load test (1 hour, 100+ requests)
  - Test queue behavior under load
  - Test memory stability (no leaks)
  - Test resource cleanup
  - **Requirement**: REQ-THRU-002, REQ-THRU-003

- [ ] **Task 6.6**: Error Recovery Testing
  - Test CLI process crashes and recovery
  - Test Data Formulator unavailability
  - Test network failures
  - Test timeout scenarios
  - **Requirement**: REQ-FAULT-001, REQ-FAULT-002, REQ-FAULT-003

- [ ] **Task 6.7**: Security Testing
  - Test input validation
  - Test path traversal prevention
  - Test code injection prevention
  - Test credential protection
  - **Requirement**: REQ-VAL-001, REQ-VAL-002, REQ-VAL-006

- [ ] **Task 6.8**: Acceptance Testing with Real Users
  - 5 test users complete typical workflows
  - Measure task success rate (target >90%)
  - Measure time to first visualization (target <2 min)
  - Gather usability feedback
  - **Requirement**: REQ-TEST-010, REQ-TEST-011, REQ-USE-001

- [ ] **Task 6.9**: Documentation - User Guide
  - Write installation instructions
  - Write getting started tutorial
  - Write common use cases with examples
  - Write troubleshooting guide
  - **Requirement**: REQ-DOC-001, REQ-DOC-002, REQ-DOC-003

- [ ] **Task 6.10**: Documentation - API Reference
  - Document all public interfaces
  - Generate API docs from docstrings
  - Create architecture diagrams
  - **Requirement**: REQ-DOC-005, REQ-DOC-006

- [ ] **Task 6.11**: Documentation - Operations Guide
  - Write deployment guide
  - Write monitoring setup guide
  - Write backup/recovery procedures
  - **Requirement**: REQ-DOC-010, REQ-DOC-011, REQ-DOC-012

- [ ] **Task 6.12**: Final Quality Check
  - Run all tests and verify 100% pass
  - Check code coverage (target >80%)
  - Run linting and type checking
  - Fix any remaining issues
  - **Requirement**: REQ-TEST-001, REQ-TEST-002

**Verification**:
```bash
# Start application
python src/main.py

# In another terminal, test end-to-end
echo "Load sales_data.csv" | python src/main.py
echo "Show me revenue trends" | python src/main.py

# Run full test suite
pytest tests/ -v --cov=src --cov-report=html

# Check coverage
open htmlcov/index.html

# Run performance tests
pytest tests/performance/ -v

# Run security tests
pytest tests/security/ -v
```

**Completion Criteria**:
- Application runs end-to-end successfully
- All acceptance tests pass
- Performance requirements met (p95 <5s, 4 concurrent users)
- Security requirements met (no vulnerabilities)
- Test coverage >80%
- Documentation complete

---

## PHASE 7: Error Handling & Resilience

**Purpose**: Enhance error handling, resilience, and operational readiness

**Status**: ⬜ Not Started | **Progress**: 0/9 tasks (0%) | **Duration**: 5 days

**Dependencies**: Phase 6 complete

### Tasks

- [ ] **Task 7.1**: Enhanced Error Messages
  - Review all error messages for clarity
  - Add specific error codes
  - Provide actionable suggestions in error messages
  - Add recovery instructions
  - **Requirement**: REQ-ERR-003, REQ-USE-003

- [ ] **Task 7.2**: Comprehensive Logging
  - Add detailed logging for all operations
  - Add request/response logging
  - Add performance logging
  - Ensure no sensitive data in logs
  - **Requirement**: REQ-LOG-001, REQ-LOG-003, REQ-LOG-004, REQ-LOG-007

- [ ] **Task 7.3**: Metrics and Monitoring
  - Implement all Prometheus metrics
  - Create Grafana dashboard templates
  - Set up alerting rules
  - Test metrics collection
  - **Requirement**: REQ-MON-001, REQ-MON-004, REQ-MON-005

- [ ] **Task 7.4**: Health Check Enhancements
  - Implement deep health checks
  - Add dependency health checks
  - Add startup/readiness probes
  - **Requirement**: REQ-AVAIL-003, REQ-AVAIL-004, REQ-MON-002, REQ-MON-003

- [ ] **Task 7.5**: Graceful Degradation
  - Implement fallback behaviors
  - Handle partial system failures
  - Maintain availability under load
  - **Requirement**: REQ-FAULT-003, REQ-FAULT-004

- [ ] **Task 7.6**: Configuration Validation
  - Validate all configuration on startup
  - Provide clear error messages for misconfigurations
  - Add configuration documentation
  - **Requirement**: REQ-CONFIG-003, REQ-CONFIG-004

- [ ] **Task 7.7**: Deployment Scripts
  - Create start.sh script
  - Create stop.sh script
  - Create health_check.sh script
  - Test on clean system
  - **Requirement**: REQ-INSTALL-001

- [ ] **Task 7.8**: Operational Procedures
  - Document startup procedure
  - Document shutdown procedure
  - Document upgrade procedure
  - Document rollback procedure
  - **Requirement**: REQ-UPDATE-001, REQ-UPDATE-002, REQ-UPDATE-003

- [ ] **Task 7.9**: Production Readiness Review
  - Security review
  - Performance review
  - Reliability review
  - Operational readiness review
  - **Deliverable**: Production readiness report

**Verification**:
```bash
# Test deployment scripts
./scripts/start.sh
./scripts/health_check.sh
./scripts/stop.sh

# Test monitoring
curl http://localhost:9090/metrics

# Test health endpoints
curl http://localhost:8081/health/live
curl http://localhost:8081/health/ready
curl http://localhost:8081/health/deep
```

**Completion Criteria**:
- All error scenarios handled gracefully
- Monitoring and alerting operational
- Deployment scripts work on clean system
- Production readiness report approved
- System meets 95% uptime SLO

---

## SUCCESS METRICS

### Functional Metrics
- [ ] User can load CSV and visualize in <2 minutes
- [ ] 90%+ task success rate in user testing
- [ ] Intent parsing accuracy >85%
- [ ] All 251 requirements addressable

### Performance Metrics
- [ ] p95 latency <5 seconds for simple requests
- [ ] p95 latency <15 seconds for complex requests
- [ ] Support 4 concurrent users
- [ ] Handle 120 requests/hour
- [ ] Process 100K row datasets

### Quality Metrics
- [ ] Unit test coverage >80%
- [ ] Integration test coverage >70%
- [ ] No critical bugs in production
- [ ] Zero data loss incidents

### Reliability Metrics
- [ ] 95% uptime during business hours
- [ ] Mean time to recovery <60 seconds
- [ ] Zero security vulnerabilities

---

## RISK REGISTER

**High Priority Risks:**
1. **CLI Process Stability**: Subprocess may crash unpredictably → Mitigation: Automatic restart, health monitoring
2. **Performance Bottleneck**: Single CLI worker slow → Mitigation: Process pool, async execution
3. **Data Formulator Compatibility**: Breaking changes in Data Formulator → Mitigation: Version pinning, integration tests

**Medium Priority Risks:**
4. **Intent Parsing Accuracy**: NLU may misunderstand requests → Mitigation: Clarifying questions, examples
5. **Memory Leaks**: Long-running sessions accumulate memory → Mitigation: Session timeouts, garbage collection
6. **Token Limits**: Large datasets exceed context window → Mitigation: Summarization, sampling

**Low Priority Risks:**
7. **Claude API Cost**: Fallback to API costs money → Mitigation: Circuit breaker, local-first strategy
8. **Platform Compatibility**: Limited to Linux/Mac → Acceptance: Document limitation

---

## NOTES

- This plan assumes 2 developers working full-time
- Phases can be parallelized where dependencies allow
- Adjust estimates based on actual progress
- Phase 0 is critical for risk identification
- Missing objective.md and R&D.md should be created in Phase 0 if needed
- Regular check-ins recommended at end of each phase
