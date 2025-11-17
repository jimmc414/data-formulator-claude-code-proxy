# Getting Started with Claude Code Data Formulator Proxy

## Overview

The Claude Code Data Formulator Proxy provides a natural language interface for data visualization, combining the power of Claude Code CLI with Microsoft Data Formulator.

## Prerequisites

Before you begin, ensure you have:

- **Python 3.11+** installed
- **Node.js 18+** installed
- **Claude Code CLI** installed (`npm install -g @anthropic-ai/claude-code`)
- **Claude authentication** set up (`claude auth`)

## Quick Start (< 10 minutes)

### 1. Install Data Formulator Backend

```bash
# Clone Data Formulator
cd /mnt/c/python
git clone https://github.com/microsoft/data-formulator.git
cd data-formulator

# Create conda environment
conda create -n data-formulator python=3.12 -y
conda activate data-formulator

# Install dependencies
npm install
pip install -r requirements.txt

# Start the backend
./local_server.sh  # Runs on http://localhost:5000
```

### 2. Set Up the Proxy

```bash
# Navigate to proxy project
cd /mnt/c/python/data-formulator-claude-code-proxy

# Create and activate virtual environment
conda create -n llm python=3.11 -y
conda activate llm

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Configure environment
cp .env.example .env
# Edit .env to set your preferences
```

### 3. Verify Installation

```bash
# Test configuration
python -c "from src.utils.config import get_config; print('Config OK')"

# Test Data Formulator connectivity
curl http://localhost:5000/api/hello

# Run tests
pytest tests/unit/utils/ -v
```

## Configuration

The proxy uses a hierarchical configuration system:

1. **config/config.yaml** - Default settings
2. **Environment variables** - Override defaults (highest priority)
3. **.env file** - Local development overrides

### Key Configuration Options

```yaml
# config/config.yaml
environment: development
debug: true

cli_pool:
  pool_size: 4              # Number of CLI workers
  timeout: 30               # Request timeout (seconds)
  model: claude-sonnet-4    # Claude model to use

data_formulator:
  base_url: http://localhost:5000
  timeout: 30

logging:
  level: INFO
  format: console           # Use 'json' for production
  file: logs/app.log
```

### Environment Variable Overrides

```bash
# CLI Pool configuration
export CLI_POOL__POOL_SIZE=8
export CLI_POOL__TIMEOUT=60

# Data Formulator configuration
export DATA_FORMULATOR__BASE_URL=http://localhost:5000

# Logging configuration
export LOGGING__LEVEL=DEBUG
export LOGGING__FORMAT=json
```

## Common Use Cases

### Loading a Dataset

```python
from src.client import DataFormulatorClient

# Create client
client = DataFormulatorClient()

# Load CSV file
await client.load_dataset("sales_data.csv")
```

### Creating a Visualization

```python
# Natural language request
result = await client.process_request(
    "Create a bar chart showing revenue by region"
)

# Returns Vega-Lite specification
print(result["chart_spec"])
```

### Transforming Data

```python
# Request data transformation
result = await client.process_request(
    "Calculate the total sales for each product category"
)
```

## Project Structure

```
data_formulator/
├── src/
│   ├── utils/          # Configuration, logging, errors
│   ├── monitoring/     # Metrics and health checks
│   ├── cli_pool/       # CLI worker pool (Phase 2)
│   ├── client/         # Data Formulator client (Phase 2)
│   └── conversation/   # Intent parsing (Phase 2)
├── tests/              # Unit and integration tests
├── config/             # Configuration files
├── docs/               # Documentation
└── logs/               # Log files (gitignored)
```

## Next Steps

- Read the [Developer Guide](developer_guide.md) to understand the architecture
- Review the [API Reference](api_reference.md) for detailed API documentation
- Check the [Deployment Guide](deployment.md) for production deployment

## Troubleshooting

### Data Formulator Not Reachable

```bash
# Verify Data Formulator is running
curl http://localhost:5000/api/hello

# Check if port is in use
lsof -i :5000
```

### Claude CLI Authentication Failed

```bash
# Re-authenticate
claude auth

# Verify authentication
claude --version
```

### Import Errors

```bash
# Ensure correct environment is activated
conda activate llm
python --version  # Should be 3.11+

# Reinstall dependencies
pip install -r requirements.txt
```

## Getting Help

- **Issues**: https://github.com/your-org/data-formulator-proxy/issues
- **Documentation**: Check the `docs/` directory
- **Logs**: Check `logs/app.log` for error details
