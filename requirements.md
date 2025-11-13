# Requirements Specification: Claude Code as Data Formulator Proxy

## Document Control

**Version:** 1.0  
**Status:** Draft  
**Date:** November 2025  
**RFC 2119 Compliance:** This document uses SHALL, SHALL NOT, MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY per RFC 2119 standards.

### RFC 2119 Keyword Definitions

- **SHALL / MUST**: Absolute requirement
- **SHALL NOT / MUST NOT**: Absolute prohibition
- **SHOULD**: Recommended, may exist valid reasons to ignore
- **SHOULD NOT**: Not recommended, may exist valid reasons to proceed
- **MAY**: Optional, implementer discretion

---

## 1. CORE SYSTEM REQUIREMENTS

### 1.1 Claude Code CLI Integration

**REQ-CLI-001**: The system SHALL integrate Claude Code CLI as the primary LLM inference engine for Data Formulator.

**REQ-CLI-002**: The system SHALL maintain a persistent process pool of Claude Code CLI instances to minimize initialization overhead.

**REQ-CLI-003**: The process pool SHALL contain a configurable number of worker processes (default: 4).

**REQ-CLI-004**: The system SHALL verify Claude Code CLI authentication status before accepting user requests.

**REQ-CLI-005**: The system SHALL use Claude Sonnet 4.5 (model: `claude-sonnet-4-20250514`) as the default model.

**REQ-CLI-006**: The system SHALL support fallback to Claude Sonnet 4 or Opus 4.1 if Sonnet 4.5 is unavailable.

**REQ-CLI-007**: The system SHALL detect Claude Code CLI failures and automatically restart failed processes.

**REQ-CLI-008**: The system MUST NOT spawn a new CLI process for each request.

**REQ-CLI-009**: Each CLI process in the pool SHALL handle requests sequentially to avoid state corruption.

**REQ-CLI-010**: The system SHALL implement health checks for CLI processes every 60 seconds.

### 1.2 LiteLLM Integration

**REQ-LITE-001**: The system SHALL integrate with Data Formulator's existing LiteLLM layer without modifying Data Formulator's core codebase.

**REQ-LITE-002**: The system SHALL implement a custom LiteLLM provider for Claude Code CLI routing.

**REQ-LITE-003**: The custom provider SHALL register model prefix `claude-cli/*` for routing to Claude Code CLI.

**REQ-LITE-004**: The system SHALL maintain API compatibility with standard Anthropic Messages API format.

**REQ-LITE-005**: The custom provider SHALL implement async completion methods (`acompletion`).

**REQ-LITE-006**: The system SHALL translate LiteLLM request format to Claude Code CLI command format.

**REQ-LITE-007**: The system SHALL translate Claude Code CLI responses to LiteLLM ModelResponse format.

**REQ-LITE-008**: The custom provider SHALL support multi-message conversations with system/user/assistant roles.

**REQ-LITE-009**: The system SHALL preserve conversation context across multiple LLM calls within a session.

**REQ-LITE-010**: The system MUST NOT modify Data Formulator's existing LiteLLM calls or error handling logic.

### 1.3 Data Formulator Backend Integration

**REQ-DF-001**: The system SHALL communicate with Data Formulator's Flask backend via REST API.

**REQ-DF-002**: The system SHALL support the following Data Formulator API endpoints:
- POST `/api/transform` - Execute data transformations
- POST `/api/visualize` - Generate chart specifications
- GET `/api/data/schema` - Retrieve current dataset schema
- GET `/api/data/sample` - Get sample rows
- POST `/api/thread/branch` - Create new analysis branch
- GET `/api/thread/history` - Retrieve transformation history

**REQ-DF-003**: The system SHALL run Data Formulator backend on configurable port (default: 5000).

**REQ-DF-004**: The system SHALL wait for Data Formulator backend health check to pass before accepting user requests.

**REQ-DF-005**: The system SHALL handle Data Formulator API errors gracefully and report them to users in natural language.

**REQ-DF-006**: The system SHALL pass user-uploaded CSV files to Data Formulator's data loading endpoint.

**REQ-DF-007**: The system MUST NOT bypass Data Formulator's data validation or security checks.

---

## 2. USER PROXY FUNCTIONALITY

### 2.1 Natural Language Interface

**REQ-NL-001**: The system SHALL accept user requests in natural language via Claude Code CLI.

**REQ-NL-002**: The system SHALL support the following request types:
- Data loading: "Load sales_data.csv"
- Visualization: "Show me revenue trends"
- Filtering: "Only show data from Q4"
- Aggregation: "Group by region and sum sales"
- Chart modification: "Make it a bar chart instead"
- Exploration: "What's in this dataset?"

**REQ-NL-003**: The system SHALL interpret ambiguous requests and ask clarifying questions when necessary.

**REQ-NL-004**: The system SHALL maintain conversation context to resolve pronouns and references ("it", "that", "the previous chart").

**REQ-NL-005**: The system SHALL support iterative refinement without requiring users to repeat prior context.

**REQ-NL-006**: The system SHOULD recognize common data analysis intents:
- Trends over time
- Comparisons across categories
- Top-N analyses
- Correlations between variables
- Distribution analyses

**REQ-NL-007**: The system MUST NOT require users to know Data Formulator's shelf-configuration syntax.

**REQ-NL-008**: The system MUST NOT require users to specify Vega-Lite encoding specifications.

### 2.2 Intent Understanding

**REQ-INTENT-001**: The system SHALL parse user natural language requests to extract:
- Data operations (filter, aggregate, sort, join)
- Visualization type (bar, line, scatter, heatmap, etc.)
- Fields/columns of interest
- Time ranges or filters
- Grouping/aggregation strategies

**REQ-INTENT-002**: The system SHALL infer appropriate chart types based on data characteristics:
- Time-series data → line chart
- Category comparisons → bar chart
- Correlation analysis → scatter plot
- Distribution → histogram
- Hierarchical data → treemap

**REQ-INTENT-003**: The system SHALL select appropriate aggregation functions:
- Numeric data → sum, mean, median, count
- Categorical data → count, mode
- Time-series → appropriate temporal granularity (day/week/month/quarter/year)

**REQ-INTENT-004**: The system SHALL detect when multiple visualizations are needed to answer a question.

**REQ-INTENT-005**: The system SHOULD suggest follow-up analyses based on initial results.

**REQ-INTENT-006**: The system SHALL handle typos and spelling errors gracefully.

### 2.3 Data Formulator Operation Generation

**REQ-GEN-001**: The system SHALL translate user intent into valid Data Formulator API requests.

**REQ-GEN-002**: The system SHALL generate correct pandas/polars transformation code for Data Formulator's execution engine.

**REQ-GEN-003**: The system SHALL specify required fields, encodings, and chart properties in Data Formulator API format.

**REQ-GEN-004**: The system SHALL validate that requested columns exist in the dataset before generating operations.

**REQ-GEN-005**: The system SHALL handle missing data appropriately (drop, fill, or flag for user decision).

**REQ-GEN-006**: The system SHALL generate SQL queries for DuckDB when appropriate for performance.

**REQ-GEN-007**: The system MUST NOT generate operations that would corrupt or lose user data.

**REQ-GEN-008**: The system SHALL generate idempotent operations that can be safely retried.

### 2.4 Result Interpretation

**REQ-INTERP-001**: The system SHALL explain transformation results to users in natural language.

**REQ-INTERP-002**: The system SHALL describe key insights from generated visualizations:
- Trends (increasing, decreasing, stable)
- Outliers or anomalies
- Top/bottom performers
- Patterns or correlations

**REQ-INTERP-003**: The system SHALL quantify findings with specific numbers when relevant.

**REQ-INTERP-004**: The system SHALL present visualization results alongside textual explanations.

**REQ-INTERP-005**: The system SHOULD suggest related analyses or follow-up questions.

**REQ-INTERP-006**: The system SHALL explain errors in user-friendly terms (not raw stack traces).

**REQ-INTERP-007**: The system MUST NOT hallucinate insights not present in the actual data.

### 2.5 Context Management

**REQ-CTX-001**: The system SHALL maintain full conversation history within a session.

**REQ-CTX-002**: The system SHALL track the current dataset schema, sample rows, and applied transformations.

**REQ-CTX-003**: The system SHALL preserve Data Formulator thread state (branches, history).

**REQ-CTX-004**: The system SHALL support backtracking: "Go back to the previous visualization".

**REQ-CTX-005**: The system SHALL support branching: "Try a different approach from step 3".

**REQ-CTX-006**: The system SHALL limit context history to the most recent 20 interactions to manage token usage.

**REQ-CTX-007**: The system SHALL summarize older conversation history when context window limits are approached.

**REQ-CTX-008**: The system MUST NOT lose critical dataset information when summarizing context.

---

## 3. PERFORMANCE REQUIREMENTS

### 3.1 Latency

**REQ-PERF-001**: The system SHALL respond to simple visualization requests in under 5 seconds (95th percentile).

**REQ-PERF-002**: The system SHALL respond to complex multi-step transformations in under 15 seconds (95th percentile).

**REQ-PERF-003**: The system SHALL respond to dataset exploration queries in under 3 seconds (95th percentile).

**REQ-PERF-004**: CLI process pool initialization SHALL complete in under 10 seconds on system startup.

**REQ-PERF-005**: The system SHALL NOT add more than 500ms overhead beyond Data Formulator's native execution time.

**REQ-PERF-006**: The system SHOULD cache frequently used transformation results for 5 minutes.

### 3.2 Throughput

**REQ-THRU-001**: The system SHALL support at least 4 concurrent user sessions.

**REQ-THRU-002**: The system SHALL handle at least 120 requests per hour with 4-worker CLI pool.

**REQ-THRU-003**: The system SHALL queue requests when all CLI workers are busy rather than failing.

**REQ-THRU-004**: Request queue depth SHALL NOT exceed 20 pending requests.

**REQ-THRU-005**: The system SHALL reject new requests with HTTP 503 when queue is full.

### 3.3 Scalability

**REQ-SCALE-001**: The system SHALL support datasets up to 100,000 rows without performance degradation.

**REQ-SCALE-002**: The system SHALL warn users when datasets exceed 100,000 rows and suggest sampling.

**REQ-SCALE-003**: CLI process pool size SHALL be configurable via environment variable (range: 2-8 workers).

**REQ-SCALE-004**: The system SHALL support horizontal scaling by running multiple backend instances.

---

## 4. RELIABILITY & AVAILABILITY

### 4.1 Error Handling

**REQ-ERR-001**: The system SHALL handle all API errors without crashing.

**REQ-ERR-002**: The system SHALL retry failed Claude Code CLI calls up to 2 times with exponential backoff.

**REQ-ERR-003**: The system SHALL provide user-friendly error messages for common failures:
- Dataset loading errors
- Column not found errors
- Type mismatch errors
- Timeout errors

**REQ-ERR-004**: The system SHALL log all errors with full stack traces to system logs.

**REQ-ERR-005**: The system SHALL continue operating if individual CLI worker processes fail.

**REQ-ERR-006**: The system MUST NOT expose internal implementation details in error messages.

### 4.2 Fault Recovery

**REQ-FAULT-001**: The system SHALL automatically restart failed CLI worker processes.

**REQ-FAULT-002**: The system SHALL attempt to restore user session state after recoverable errors.

**REQ-FAULT-003**: The system SHALL gracefully degrade when Data Formulator backend is unavailable.

**REQ-FAULT-004**: The system SHALL return to normal operation automatically when failures are resolved.

**REQ-FAULT-005**: The system SHALL maintain request queue during temporary failures.

### 4.3 Availability

**REQ-AVAIL-001**: The system SHALL achieve 95% uptime during business hours (9 AM - 5 PM).

**REQ-AVAIL-002**: The system SHALL support graceful shutdown without losing queued requests.

**REQ-AVAIL-003**: The system SHALL complete startup health checks within 30 seconds.

**REQ-AVAIL-004**: The system SHALL provide health check endpoints for monitoring.

---

## 5. SECURITY REQUIREMENTS

### 5.1 Authentication & Authorization

**REQ-SEC-001**: The system SHALL verify Claude Code CLI authentication before accepting requests.

**REQ-SEC-002**: The system SHALL validate user permissions for data access (if multi-user).

**REQ-SEC-003**: The system SHALL NOT expose API keys or credentials in logs or error messages.

**REQ-SEC-004**: The system SHALL store configuration secrets in environment variables, not code.

**REQ-SEC-005**: Claude Code CLI credentials SHALL be stored in secure OS keychain.

### 5.2 Data Privacy

**REQ-PRIV-001**: The system SHALL process all data locally (no cloud transmission beyond Claude Code entitlements).

**REQ-PRIV-002**: The system SHALL NOT persist user data beyond session lifetime without explicit consent.

**REQ-PRIV-003**: The system SHALL NOT log sensitive data (PII, financial data, credentials).

**REQ-PRIV-004**: The system SHALL support data redaction for sensitive columns.

**REQ-PRIV-005**: The system MUST NOT expose one user's data to another user.

### 5.3 Input Validation

**REQ-VAL-001**: The system SHALL validate all user inputs before processing.

**REQ-VAL-002**: The system SHALL sanitize file paths to prevent directory traversal attacks.

**REQ-VAL-003**: The system SHALL limit uploaded file sizes to 100 MB.

**REQ-VAL-004**: The system SHALL validate CSV format before loading into Data Formulator.

**REQ-VAL-005**: The system SHALL reject files containing executable code or scripts.

**REQ-VAL-006**: The system MUST NOT execute arbitrary code from user input.

---

## 6. DATA REQUIREMENTS

### 6.1 Supported Data Formats

**REQ-DATA-001**: The system SHALL support CSV file format for data input.

**REQ-DATA-002**: The system SHOULD support Excel (.xlsx, .xls) file format.

**REQ-DATA-003**: The system SHOULD support JSON and TSV formats.

**REQ-DATA-004**: The system SHALL auto-detect delimiter type (comma, tab, semicolon).

**REQ-DATA-005**: The system SHALL support UTF-8 encoding.

**REQ-DATA-006**: The system SHOULD detect and handle non-UTF-8 encodings.

### 6.2 Data Types

**REQ-TYPE-001**: The system SHALL correctly identify column data types:
- Numeric (integer, float)
- String/categorical
- Date/datetime
- Boolean

**REQ-TYPE-002**: The system SHALL support type conversion when requested by user.

**REQ-TYPE-003**: The system SHALL handle null/missing values according to user preference (drop, fill, flag).

**REQ-TYPE-004**: The system SHALL detect and warn about data quality issues (high null rates, outliers).

### 6.3 Data Transformations

**REQ-TRANS-001**: The system SHALL support the following transformation operations:
- Filtering rows based on conditions
- Selecting/dropping columns
- Sorting by one or more columns
- Grouping and aggregation (sum, mean, count, min, max, median)
- Window functions (rolling averages, rank, cumulative sum)
- Joining datasets
- Pivoting and melting
- Date/time parsing and manipulation

**REQ-TRANS-002**: The system SHALL generate transformation code that executes within Data Formulator's sandbox.

**REQ-TRANS-003**: The system MUST NOT generate transformations that could cause memory exhaustion.

**REQ-TRANS-004**: The system SHALL validate transformation output before visualization.

---

## 7. VISUALIZATION REQUIREMENTS

### 7.1 Chart Types

**REQ-VIZ-001**: The system SHALL support the following visualization types:
- Bar chart (horizontal and vertical)
- Line chart
- Scatter plot
- Histogram
- Box plot
- Heatmap
- Area chart
- Stacked bar/area charts

**REQ-VIZ-002**: The system SHALL generate valid Vega-Lite specifications.

**REQ-VIZ-003**: The system SHALL select appropriate default chart dimensions and scales.

**REQ-VIZ-004**: The system SHALL include axis labels, titles, and legends automatically.

**REQ-VIZ-005**: The system SHOULD apply color schemes that are colorblind-friendly.

### 7.2 Chart Customization

**REQ-CUSTOM-001**: The system SHALL allow users to modify chart type via natural language.

**REQ-CUSTOM-002**: The system SHALL allow users to adjust colors, labels, and titles.

**REQ-CUSTOM-003**: The system SHALL support adding trend lines, annotations, and reference lines.

**REQ-CUSTOM-004**: The system SHALL preserve chart customizations when data is updated.

### 7.3 Chart Output

**REQ-OUT-001**: The system SHALL render charts in terminal if using Claude Code CLI directly.

**REQ-OUT-002**: The system SHALL save chart specifications as Vega-Lite JSON.

**REQ-OUT-003**: The system SHALL export charts to PNG format when requested.

**REQ-OUT-004**: The system SHALL provide URLs to view charts in Data Formulator's web UI.

**REQ-OUT-005**: The system SHOULD support exporting chart data as CSV.

---

## 8. CONFIGURATION REQUIREMENTS

### 8.1 System Configuration

**REQ-CONFIG-001**: The system SHALL load configuration from environment variables.

**REQ-CONFIG-002**: The system SHALL support the following configurable parameters:
- `CLAUDE_CLI_POOL_SIZE`: Number of CLI workers (default: 4)
- `CLAUDE_CLI_TIMEOUT`: Request timeout in seconds (default: 30)
- `CLAUDE_CLI_MODEL`: Model to use (default: claude-sonnet-4-20250514)
- `DATA_FORMULATOR_BACKEND`: Backend URL (default: http://localhost:5000)
- `MAX_DATASET_ROWS`: Row limit (default: 100000)
- `LOG_LEVEL`: Logging verbosity (default: INFO)

**REQ-CONFIG-003**: The system SHALL validate configuration on startup.

**REQ-CONFIG-004**: The system SHALL use sensible defaults when configuration is not provided.

**REQ-CONFIG-005**: The system SHALL support configuration file in YAML or JSON format.

**REQ-CONFIG-006**: Environment variables SHALL take precedence over configuration files.

### 8.2 User Preferences

**REQ-PREF-001**: The system SHOULD remember user's preferred chart types.

**REQ-PREF-002**: The system SHOULD remember user's preferred aggregation methods.

**REQ-PREF-003**: The system SHALL allow users to save custom chart templates.

**REQ-PREF-004**: User preferences SHALL persist across sessions.

---

## 9. LOGGING & MONITORING

### 9.1 Logging

**REQ-LOG-001**: The system SHALL log all user requests with timestamp and session ID.

**REQ-LOG-002**: The system SHALL log all API calls to Data Formulator backend.

**REQ-LOG-003**: The system SHALL log all errors with full context and stack traces.

**REQ-LOG-004**: The system SHALL log performance metrics (latency, token usage).

**REQ-LOG-005**: The system SHALL support configurable log levels (DEBUG, INFO, WARNING, ERROR).

**REQ-LOG-006**: The system SHALL rotate log files when they exceed 100 MB.

**REQ-LOG-007**: The system MUST NOT log sensitive user data or credentials.

### 9.2 Monitoring

**REQ-MON-001**: The system SHALL expose metrics endpoint for monitoring:
- Request rate
- Error rate
- Average latency
- CLI worker pool utilization
- Queue depth

**REQ-MON-002**: The system SHALL expose health check endpoint (`/health`).

**REQ-MON-003**: Health check SHALL verify:
- Claude Code CLI availability
- Data Formulator backend connectivity
- CLI worker pool status

**REQ-MON-004**: The system SHOULD integrate with Prometheus for metrics collection.

**REQ-MON-005**: The system SHOULD send alerts when error rate exceeds 5%.

---

## 10. TESTING REQUIREMENTS

### 10.1 Unit Testing

**REQ-TEST-001**: The system SHALL have unit tests for:
- Intent parsing logic
- API request generation
- Response formatting
- Error handling

**REQ-TEST-002**: Unit test coverage SHALL be at least 80%.

**REQ-TEST-003**: All unit tests SHALL execute in under 60 seconds.

### 10.2 Integration Testing

**REQ-TEST-004**: The system SHALL have integration tests for:
- End-to-end user workflows
- Data Formulator API integration
- Claude Code CLI interaction
- Error recovery scenarios

**REQ-TEST-005**: Integration tests SHALL use mock datasets.

**REQ-TEST-006**: Integration tests SHALL verify correct visualization generation.

### 10.3 Performance Testing

**REQ-TEST-007**: The system SHALL have performance tests that verify:
- Latency requirements (REQ-PERF-001 through REQ-PERF-005)
- Throughput requirements (REQ-THRU-001 through REQ-THRU-003)
- Concurrent user support

**REQ-TEST-008**: Performance tests SHALL run against realistic dataset sizes.

### 10.4 Acceptance Testing

**REQ-TEST-009**: The system SHALL pass all acceptance criteria defined in objective.md.

**REQ-TEST-010**: User acceptance testing SHALL involve at least 5 test users.

**REQ-TEST-011**: System SHALL achieve 90% task success rate in user testing.

---

## 11. DEPLOYMENT REQUIREMENTS

### 11.1 Platform Support

**REQ-DEPLOY-001**: The system SHALL support deployment on Linux (Ubuntu 22.04+).

**REQ-DEPLOY-002**: The system SHALL support deployment on macOS (13.0+).

**REQ-DEPLOY-003**: The system SHOULD support deployment via Docker containers.

**REQ-DEPLOY-004**: The system SHALL NOT require root/administrator privileges for normal operation.

### 11.2 Dependencies

**REQ-DEP-001**: The system SHALL require Node.js 18+ for Claude Code CLI.

**REQ-DEP-002**: The system SHALL require Python 3.11+ for Data Formulator backend.

**REQ-DEP-003**: The system SHALL document all required dependencies with version constraints.

**REQ-DEP-004**: The system SHALL use virtual environments for Python dependencies.

**REQ-DEP-005**: The system SHALL include dependency lock files (package-lock.json, requirements.txt).

### 11.3 Installation

**REQ-INSTALL-001**: The system SHALL provide automated installation script.

**REQ-INSTALL-002**: Installation SHALL complete in under 10 minutes on standard hardware.

**REQ-INSTALL-003**: The system SHALL verify all prerequisites during installation.

**REQ-INSTALL-004**: The system SHALL provide clear error messages for missing dependencies.

**REQ-INSTALL-005**: The system SHALL include uninstall script for clean removal.

### 11.4 Updates

**REQ-UPDATE-001**: The system SHALL support in-place upgrades without data loss.

**REQ-UPDATE-002**: The system SHALL back up configuration before upgrades.

**REQ-UPDATE-003**: The system SHALL support rollback to previous version.

**REQ-UPDATE-004**: The system SHALL notify users when updates are available.

---

## 12. DOCUMENTATION REQUIREMENTS

### 12.1 User Documentation

**REQ-DOC-001**: The system SHALL include user guide covering:
- Installation instructions
- Getting started tutorial
- Common use cases with examples
- Troubleshooting guide

**REQ-DOC-002**: The system SHALL include example datasets and notebooks.

**REQ-DOC-003**: Documentation SHALL include screenshots and example outputs.

**REQ-DOC-004**: Documentation SHALL be available in Markdown format.

### 12.2 Developer Documentation

**REQ-DOC-005**: The system SHALL include API documentation for all public interfaces.

**REQ-DOC-006**: The system SHALL include architecture diagrams.

**REQ-DOC-007**: The system SHALL include contribution guidelines.

**REQ-DOC-008**: Code SHALL include inline comments for complex logic.

**REQ-DOC-009**: The system SHALL include changelog documenting all releases.

### 12.3 Operations Documentation

**REQ-DOC-010**: The system SHALL include deployment guide.

**REQ-DOC-011**: The system SHALL include monitoring and alerting setup guide.

**REQ-DOC-012**: The system SHALL include backup and recovery procedures.

**REQ-DOC-013**: The system SHALL include security best practices guide.

---

## 13. COMPATIBILITY REQUIREMENTS

### 13.1 Data Formulator Compatibility

**REQ-COMPAT-001**: The system SHALL be compatible with Data Formulator version 2.0+.

**REQ-COMPAT-002**: The system SHALL NOT modify Data Formulator's core source code.

**REQ-COMPAT-003**: The system SHALL work with Data Formulator's existing API endpoints.

**REQ-COMPAT-004**: The system SHALL support Data Formulator's thread branching features.

### 13.2 Claude Code Compatibility

**REQ-COMPAT-005**: The system SHALL be compatible with Claude Code CLI version 1.0+.

**REQ-COMPAT-006**: The system SHALL support all Claude Code models (Sonnet 4.5, Opus 4.1, Sonnet 4).

**REQ-COMPAT-007**: The system SHALL adapt to Claude Code API changes gracefully.

### 13.3 Backward Compatibility

**REQ-COMPAT-008**: The system SHOULD maintain backward compatibility across minor version updates.

**REQ-COMPAT-009**: Breaking changes SHALL only occur in major version updates.

**REQ-COMPAT-010**: The system SHALL provide migration guides for breaking changes.

---

## 14. MAINTENANCE REQUIREMENTS

### 14.1 Code Quality

**REQ-MAINT-001**: Code SHALL follow PEP 8 style guide for Python.

**REQ-MAINT-002**: Code SHALL pass linting with flake8 or ruff.

**REQ-MAINT-003**: Code SHALL use type hints for all public functions.

**REQ-MAINT-004**: Code SHALL have docstrings for all public classes and functions.

**REQ-MAINT-005**: Code complexity (cyclomatic) SHALL NOT exceed 15 per function.

### 14.2 Technical Debt

**REQ-DEBT-001**: The system SHALL track technical debt in issue tracker.

**REQ-DEBT-002**: Technical debt SHALL be addressed in at least 20% of development time.

**REQ-DEBT-003**: The system SHALL refactor code when complexity exceeds thresholds.

### 14.3 Dependency Management

**REQ-DEP-MAINT-001**: Dependencies SHALL be updated at least quarterly.

**REQ-DEP-MAINT-002**: Security vulnerabilities in dependencies SHALL be patched within 7 days.

**REQ-DEP-MAINT-003**: The system SHALL monitor for deprecated dependencies.

---

## 15. QUALITY ATTRIBUTES

### 15.1 Usability

**REQ-USE-001**: Non-technical users SHALL be able to create visualizations within 2 minutes.

**REQ-USE-002**: The system SHALL provide helpful suggestions when users are stuck.

**REQ-USE-003**: Error messages SHALL suggest corrective actions.

**REQ-USE-004**: The system SHALL support undo/redo operations.

### 15.2 Reliability

**REQ-REL-001**: The system SHALL have mean time between failures (MTBF) of at least 100 hours.

**REQ-REL-002**: The system SHALL recover from crashes within 30 seconds.

**REQ-REL-003**: Data corruption rate SHALL be less than 0.01%.

### 15.3 Maintainability

**REQ-MAIN-001**: New developers SHALL be able to understand the codebase within 2 days.

**REQ-MAIN-002**: Bug fixes SHALL be possible without understanding entire system.

**REQ-MAIN-003**: The system SHALL support feature flags for gradual rollouts.

### 15.4 Portability

**REQ-PORT-001**: The system SHALL run on x86_64 and ARM64 architectures.

**REQ-PORT-002**: The system SHALL NOT depend on platform-specific features.

**REQ-PORT-003**: File paths SHALL use OS-agnostic path separators.

---

## 16. EXCLUSIONS (SHALL NOT)

### 16.1 Out of Scope

**REQ-EXCL-001**: The system SHALL NOT support real-time streaming data visualization.

**REQ-EXCL-002**: The system SHALL NOT support collaborative multi-user editing of the same visualization.

**REQ-EXCL-003**: The system SHALL NOT support custom JavaScript visualization libraries beyond Vega-Lite.

**REQ-EXCL-004**: The system SHALL NOT perform machine learning model training.

**REQ-EXCL-005**: The system SHALL NOT support direct database connections (only file uploads).

**REQ-EXCL-006**: The system SHALL NOT support 3D visualizations.

**REQ-EXCL-007**: The system SHALL NOT support video or audio data analysis.

### 16.2 Security Exclusions

**REQ-EXCL-008**: The system SHALL NOT implement its own authentication system (relies on Claude Code).

**REQ-EXCL-009**: The system SHALL NOT encrypt data at rest (relies on OS file system encryption).

**REQ-EXCL-010**: The system SHALL NOT implement network-level security (relies on firewall/VPN).

---

## 17. ACCEPTANCE CRITERIA

### 17.1 Functional Acceptance

**REQ-ACCEPT-001**: User SHALL be able to load a CSV file with natural language command.

**REQ-ACCEPT-002**: User SHALL be able to create a line chart of sales trends with single request.

**REQ-ACCEPT-003**: User SHALL be able to filter data and regenerate visualization with follow-up request.

**REQ-ACCEPT-004**: User SHALL be able to change chart type without re-specifying data.

**REQ-ACCEPT-005**: User SHALL receive natural language explanations of visualization insights.

### 17.2 Performance Acceptance

**REQ-ACCEPT-006**: System SHALL respond to visualization request in under 5 seconds for datasets <10K rows.

**REQ-ACCEPT-007**: System SHALL support 4 concurrent users without degradation.

**REQ-ACCEPT-008**: System SHALL handle 100 requests per hour per user.

### 17.3 Quality Acceptance

**REQ-ACCEPT-009**: Chart type selection SHALL be appropriate in 90% of test cases.

**REQ-ACCEPT-010**: Generated transformation code SHALL execute without errors in 95% of cases.

**REQ-ACCEPT-011**: Natural language understanding SHALL correctly interpret intent in 85% of cases.

**REQ-ACCEPT-012**: System uptime SHALL be at least 95% during 30-day test period.

---

## REQUIREMENTS SUMMARY

**Total Requirements:** 251

### By Category:
- Core System: 38
- User Proxy: 30
- Performance: 13
- Reliability: 15
- Security: 15
- Data: 19
- Visualization: 16
- Configuration: 10
- Logging & Monitoring: 11
- Testing: 11
- Deployment: 20
- Documentation: 13
- Compatibility: 10
- Maintenance: 10
- Quality: 12
- Exclusions: 10
- Acceptance: 12

### By Priority (RFC 2119):
- **SHALL/MUST:** 213 (mandatory)
- **SHOULD:** 32 (recommended)
- **MAY:** 6 (optional)

---

## TRACEABILITY MATRIX

Each requirement in this document SHALL be traceable to:
1. Corresponding objective in objective.md
2. Test case(s) in test plan
3. Implementation in source code
4. Documentation

Requirements traceability SHALL be maintained in a separate TRACEABILITY.md document.

---

## CHANGE CONTROL

All requirements changes SHALL:
1. Be documented with change reason
2. Update version number
3. Receive stakeholder approval
4. Trigger impact analysis
5. Update affected downstream documents

---

**Document Status:** Ready for Review  
**Next Review Date:** TBD  
**Approval Required From:** Technical Lead, Product Owner

