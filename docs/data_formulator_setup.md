# Data Formulator Setup Documentation

**Date**: 2025-11-12
**Phase**: 1 - Environment & Infrastructure Setup
**Task**: 1.2 - Data Formulator Setup

---

## Overview

Successfully set up Microsoft Data Formulator as a dependency for the Claude Code proxy project. Data Formulator provides the backend API for data transformation and visualization that the proxy will orchestrate.

---

## Setup Summary

### 1. Repository Cloned
- **Location**: `/mnt/c/python/data-formulator/`
- **Source**: `https://github.com/microsoft/data-formulator`
- **Version**: v0.5.0.1

### 2. Python Environment Created
**Issue Encountered**: Data Formulator requires Python >= 3.12, but proxy project uses Python 3.11.11.

**Resolution**: Created separate conda environment for Data Formulator:
```bash
conda create -n data-formulator python=3.12 -y
conda activate data-formulator
```

### 3. Dependencies Installed
```bash
cd /mnt/c/python/data-formulator
pip install -r requirements.txt
```

**Key Dependencies Installed:**
- jupyter
- pandas 2.3.3
- numpy 2.3.4
- flask 3.1.2
- flask-cors 6.0.1
- openai 2.7.2
- litellm 1.79.3
- duckdb 1.4.2
- and 15+ more (see requirements.txt)

### 4. Environment Configuration

**Created `.env` file:**
```bash
DISABLE_DISPLAY_KEYS=false
EXEC_PYTHON_IN_SUBPROCESS=false
LOCAL_DB_DIR=
```

**Created `api-keys.env` file:**
```bash
# Anthropic enabled for proxy development
ANTHROPIC_ENABLED=true
ANTHROPIC_API_KEY=placeholder-will-use-cli-proxy
ANTHROPIC_MODELS=claude-sonnet-4-20250514

# Other providers disabled
OPENAI_ENABLED=false
AZURE_ENABLED=false
OLLAMA_ENABLED=false
```

**Note**: The ANTHROPIC_API_KEY is a placeholder. The actual LLM calls will be routed through the Claude Code CLI proxy (custom LiteLLM provider) in Phase 3.

### 5. Server Started

```bash
./local_server.sh
```

**Server Details:**
- **Status**: ✅ Running
- **URL**: http://127.0.0.1:5000
- **Environment**: Development mode (Flask debug enabled)
- **Process**: Running in background

**Verification**:
```bash
curl http://localhost:5000/api/hello
# Returns Vega-Lite chart specification - backend working!
```

---

## Important Notes

### Python Version Conflict

**Issue**: Data Formulator requires Python >= 3.12 (from pyproject.toml line 9)
**Proxy Project**: Uses Python 3.11.11 (per architecture.md)

**Solution**: Separate conda environments:
- `llm` environment (Python 3.11.11): For proxy project
- `data-formulator` environment (Python 3.12.12): For Data Formulator

**Impact**: When running Data Formulator, must use Python 3.12 environment. Proxy project development uses Python 3.11 environment. This is acceptable for Phase 1 setup.

### Frontend Not Built

The Data Formulator frontend (TypeScript/Vite) has NOT been built. For proxy development, only the backend API is needed.

**Frontend build would require:**
```bash
yarn install
yarn build
```

**Decision**: Skip frontend build for now. Proxy only needs backend API endpoints.

### API Endpoints Available

Data Formulator exposes these API endpoints (from architecture.md):
- `/api/data/load` - Upload CSV files
- `/api/data/{dataset_id}/schema` - Get dataset schema
- `/api/data/{dataset_id}/sample` - Get sample rows
- `/api/transform` - Execute transformations
- `/api/visualize` - Generate visualizations
- `/api/thread/*` - Thread management (branching)
- `/api/hello` - Test endpoint (returns example chart)

---

## Verification Checklist

- [x] Data Formulator repository cloned
- [x] Python 3.12 conda environment created
- [x] All dependencies installed successfully
- [x] Environment variables configured
- [x] Backend server running on port 5000
- [x] API endpoint responding (tested `/api/hello`)
- [x] Setup documented

---

## Starting Data Formulator

### For Development

```bash
# Activate Python 3.12 environment
conda activate data-formulator

# Navigate to Data Formulator directory
cd /mnt/c/python/data-formulator

# Start server (runs in foreground)
./local_server.sh

# Or run in background
nohup ./local_server.sh > data_formulator.log 2>&1 &
```

### Stopping Data Formulator

```bash
# Find the process
ps aux | grep "data_formulator"

# Kill it
kill <PID>

# Or use pkill
pkill -f "data_formulator"
```

---

## Integration with Proxy

The proxy project will integrate with Data Formulator in Phase 3-5:

1. **Phase 3**: Custom LiteLLM provider routes LLM calls to Claude Code CLI
2. **Phase 4**: Data Formulator client wraps API calls to Data Formulator
3. **Phase 5**: Conversation manager orchestrates user requests → Data Formulator transformations

For Phase 1, Data Formulator just needs to be accessible on port 5000 for integration testing in later phases.

---

## Troubleshooting

### Server Won't Start

**Check Python version:**
```bash
python --version  # Should be 3.12.x
```

**Check conda environment:**
```bash
conda env list  # data-formulator should be active (*)
```

**Check port 5000:**
```bash
lsof -i :5000  # See if port is already in use
```

### API Not Responding

**Check server logs:**
```bash
# If running in background
tail -f data_formulator.log

# Check Flask debug output
```

**Test with curl:**
```bash
curl -v http://localhost:5000/api/hello
```

---

## Task 1.2 Completion

**Status**: ✅ **COMPLETE**
**Date**: 2025-11-12
**Duration**: ~60 minutes
**Blockers Resolved**: Python version conflict (created separate environment)

**Next Task**: Task 1.3 - Project Structure Creation
