# Developer Guide

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git
- Claude Code CLI
- Data Formulator backend running

### Clone and Setup

```bash
# Clone repository
git clone https://github.com/your-org/data-formulator-proxy.git
cd data-formulator-proxy

# Create virtual environment
conda create -n llm python=3.11 -y
conda activate llm

# Install dependencies (including dev tools)
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Code Quality Standards

### Formatting and Linting

We use **Ruff** for linting and **Black** for formatting (100 char line length).

```bash
# Check code quality
ruff check src/ tests/
black --check src/ tests/
mypy src/

# Auto-fix issues
ruff check --fix src/ tests/
black src/ tests/
```

### Type Checking

All code must have type annotations and pass mypy strict mode:

```bash
# Run type checker
mypy src/

# All functions must be typed
def process_request(data: dict[str, Any]) -> str:
    ...
```

### Code Quality Configuration

All tools configured in `pyproject.toml`:
- **Ruff**: 30+ rule categories enabled
- **Black**: 100 char line length
- **Mypy**: Strict mode with full type checking
- **Pytest**: 80% coverage requirement

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/unit/utils/test_config.py -v

# Run with coverage
pytest --cov=src --cov-report=html

# Run only unit tests
pytest tests/unit/ -v
```

### Writing Tests

All tests must follow pytest conventions:

```python
# tests/unit/test_example.py
import pytest

def test_function_name():
    """Test description."""
    result = my_function()
    assert result == expected_value

@pytest.mark.asyncio
async def test_async_function():
    """Test async function."""
    result = await async_function()
    assert result is not None
```

### Test Coverage Requirements

- **Minimum**: 80% line coverage
- **Target**: 90%+ for new code
- **Infrastructure code**: 95%+ coverage (config, logging, errors)

## Architecture Overview

### Component Structure

```
src/
├── utils/          # Shared utilities (Phase 1)
│   ├── config.py       # Configuration management
│   ├── logging.py      # Structured logging
│   └── errors.py       # Custom exceptions
├── monitoring/     # Monitoring & health (Phase 1)
│   ├── metrics.py      # Prometheus metrics
│   └── health.py       # Health check endpoints
├── cli_pool/       # CLI worker pool (Phase 2)
├── client/         # Data Formulator client (Phase 2)
├── conversation/   # Intent parsing (Phase 2)
└── provider/       # Proxy orchestration (Phase 4)
```

### Design Principles

1. **Type Safety**: All code fully typed with mypy strict mode
2. **Error Handling**: Custom exception hierarchy with error codes
3. **Observability**: Structured logging + Prometheus metrics
4. **Testability**: Dependency injection, mocks for external services
5. **Configuration**: YAML + env vars, no hardcoded values

## Configuration Management

### Pydantic V2 Settings

```python
from src.utils.config import get_config

# Singleton pattern
config = get_config()

# Access nested config
pool_size = config.cli_pool.pool_size
log_level = config.logging.level
```

### Adding New Configuration

1. Add config class in `src/utils/config.py`:
```python
class NewFeatureConfig(BaseModel):
    setting: str = Field(default="value")
```

2. Add to main Config class:
```python
class Config(BaseSettings):
    new_feature: NewFeatureConfig = Field(default_factory=NewFeatureConfig)
```

3. Add to `config/config.yaml`:
```yaml
new_feature:
  setting: value
```

## Logging

### Structured Logging with Structlog

```python
from src.utils.logging import get_logger, bind_context

# Get component logger
log = get_logger("my_component")

# Log with structured data
log.info("event_name", key1="value1", count=42)

# Bind context for all logs
bind_context(request_id="req-123", session_id="sess-456")
log.info("processing")  # Automatically includes context
```

### Log Levels

- **DEBUG**: Detailed diagnostic information
- **INFO**: General informational messages
- **WARNING**: Warning messages for concerning situations
- **ERROR**: Error messages for failures

## Error Handling

### Using Custom Exceptions

```python
from src.utils.errors import CLIProcessError, DataFormulatorAPIError

# Raise with context
raise CLIProcessError(
    "Worker process crashed",
    process_id="worker-1",
    exit_code=1
)

# Catch hierarchy
try:
    ...
except CLIError:  # Catches all CLI-related errors
    log.error("CLI error occurred")
```

### Exception Hierarchy

- `ProxyError` (base)
  - `CLIError` → CLI-related errors
  - `DataFormulatorError` → DF backend errors
  - `ConversationError` → Intent parsing errors
  - `ConfigurationError` → Config validation errors

## Contributing Guidelines

### Pull Request Process

1. Create feature branch: `git checkout -b feature/my-feature`
2. Write code with tests (80%+ coverage)
3. Run code quality checks:
   ```bash
   ruff check --fix src/ tests/
   black src/ tests/
   mypy src/
   pytest
   ```
4. Update documentation if needed
5. Create PR with descriptive title and description

### Commit Message Convention

```
type(scope): Short description

Longer description if needed.

- Bullet points for details
```

**Types**: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`

**Examples**:
- `feat(cli-pool): Add worker health checks`
- `fix(config): Handle missing YAML file gracefully`
- `docs(readme): Update installation instructions`

### Code Review Checklist

- [ ] Tests pass (`pytest`)
- [ ] Coverage ≥ 80% (`pytest --cov`)
- [ ] Linting passes (`ruff check`)
- [ ] Formatting passes (`black --check`)
- [ ] Type checking passes (`mypy src/`)
- [ ] Documentation updated
- [ ] Commit messages follow convention

## Debugging Tips

### Enable Debug Logging

```bash
# Set environment variable
export LOGGING__LEVEL=DEBUG

# Or in config.yaml
logging:
  level: DEBUG
```

### Use pdb for Debugging

```python
import pdb; pdb.set_trace()
```

### Check Logs

```bash
# Tail log file
tail -f logs/app.log

# Search logs
grep "ERROR" logs/app.log
```

## Useful Commands

```bash
# Run development server (future)
python -m src.main

# Run tests with verbose output
pytest -vv

# Generate coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html

# Check outdated dependencies
pip list --outdated
```

## Additional Resources

- [Architecture Documentation](architecture.md)
- [API Reference](api_reference.md)
- [Testing Strategy](testing_strategy.md)
- [Deployment Guide](deployment.md)
