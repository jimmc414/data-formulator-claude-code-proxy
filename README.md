# Claude Code as Data Formulator Proxy

**Transform data through natural language conversations powered by Claude Code CLI**

## Overview

This project enables users to interact with Microsoft's Data Formulator through natural language, where Claude Code CLI acts as both the AI inference engine and intelligent user proxy - translating plain English requests into data transformations and visualizations.

### Key Benefits

- **Natural Conversation**: "Show me sales trends by region" instead of manual UI configuration
- **No Technical Knowledge Required**: Claude Code understands intent, not syntax
- **Iterative Refinement**: "Now filter to Q4" or "Make it a bar chart instead"
- **Context Awareness**: Maintains conversation history across multi-turn interactions
- **Intelligent Defaults**: Automatically chooses appropriate chart types and transformations

## Architecture

```
User → Natural Language Request → Claude Code CLI →
    ↓ (understands intent)
    ↓ (generates Data Formulator operations)
    ↓ (executes transformations)
    ↓ (returns visualizations)
User ← Plain English Explanation + Visual Results
```

### Dual-Layer Design

1. **Inference Engine Layer**: Claude Code CLI replaces cloud-based LLM calls through custom LiteLLM provider
2. **User Proxy Layer**: Intelligent conversational interface orchestrating Data Formulator operations

## Technology Stack

- **Python 3.11+**: Core proxy implementation
- **Node.js 18+**: Claude Code CLI
- **Data Formulator**: Microsoft's data visualization framework (separate deployment)
- **LiteLLM**: Multi-provider LLM abstraction
- **Flask**: Data Formulator backend API
- **Pydantic v2**: Configuration and data validation
- **pytest**: Testing framework

## Project Status

**Current Phase**: Phase 1 - Environment & Infrastructure Setup

**Completed Tasks**:
- ✅ System prerequisites verified (Python 3.11.11, Node.js 22.19.0, Claude Code 2.0.37)
- ✅ Data Formulator set up and running on port 5000
- ✅ Project structure created

**Overall Progress**: 3/96 tasks (3%)

See `IMPLEMENTATION_PLAN.md` for detailed phase breakdown.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Claude Code CLI (`npm install -g @anthropic-ai/claude-code`)
- Data Formulator running on port 5000 (see `docs/data_formulator_setup.md`)

### Installation

```bash
# Clone repository
git clone <repository-url>
cd data-formulator-claude-code-proxy

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your configuration

# Run proxy
python src/main.py
```

## Documentation

- **Setup Guides**:
  - `docs/system_requirements.md` - System prerequisites and verification
  - `docs/data_formulator_setup.md` - Data Formulator installation and configuration

- **Architecture & Planning** (Phase 0 deliverables):
  - `docs/input_analysis.md` - Input document analysis
  - `docs/requirements_traceability.md` - Requirements mapping (255 requirements)
  - `docs/risk_assessment.md` - Risk identification and mitigation (24 risks)
  - `docs/domain_model.md` - Domain entities and relationships (13 entities)
  - `docs/tech_stack_validation.md` - Technology stack validation (32 dependencies)
  - `docs/testing_strategy.md` - Testing approach (5-level pyramid)
  - `docs/deployment_plan.md` - Deployment models and procedures

- **Project Planning**:
  - `IMPLEMENTATION_PLAN.md` - Complete 8-phase implementation plan
  - `objective.md` - High-level project vision and goals
  - `architecture.md` - Detailed system architecture (70KB)
  - `requirements.md` - Comprehensive requirements specification (251 requirements)
  - `implementation.md` - Phase-by-phase implementation guide

## Development

### Project Structure

```
data-formulator-claude-code-proxy/
├── src/                    # Source code
│   ├── cli_pool/          # Claude Code CLI process pool management
│   ├── provider/          # Custom LiteLLM provider
│   ├── client/            # Data Formulator API client
│   ├── conversation/      # Conversation manager and intent parsing
│   ├── utils/             # Configuration, logging, errors
│   └── monitoring/        # Health checks and metrics
├── tests/                 # Test suites
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── performance/      # Performance tests
├── config/               # Configuration files
├── docs/                 # Documentation
├── scripts/              # Deployment and utility scripts
└── logs/                 # Application logs
```

### Running Tests

```bash
pytest tests/ -v --cov=src
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## Features (Planned)

### Phase 2-3: Core Infrastructure
- CLI process pool (4 persistent workers)
- Custom LiteLLM provider integration
- Automatic fallback to Anthropic API

### Phase 4-5: User Interface
- Data Formulator client with error handling
- Natural language intent parsing
- Context-aware conversation management
- Multi-turn conversation support

### Phase 6-7: Production Readiness
- Comprehensive testing (80%+ coverage)
- Performance optimization (p95 <5s latency)
- Error handling and resilience
- Monitoring and observability (Prometheus + Grafana)

## Requirements

### Functional
- 255 total requirements (213 SHALL, 32 SHOULD, 10 MAY)
- 100% requirements coverage validated in Phase 0
- See `docs/requirements_traceability.md` for complete mapping

### Performance Targets
- p95 latency <5 seconds for simple requests
- p95 latency <15 seconds for complex requests
- Support 4+ concurrent users
- Handle 120 requests/hour

### Quality Targets
- Unit test coverage >80%
- Integration test coverage >70%
- 95% uptime during business hours
- 90%+ task success rate in user testing

## License

MIT License (see LICENSE file)

## Contributing

This is a research prototype. See `docs/guides/development.md` for contribution guidelines (coming in Phase 1).

## Support

- **Documentation**: See `docs/` directory
- **Issues**: Use GitHub Issues for bug reports
- **Discussions**: Use GitHub Discussions for questions

## Acknowledgments

- **Microsoft Research**: Data Formulator framework
- **Anthropic**: Claude Code CLI
- **BerriAI**: LiteLLM multi-provider abstraction

---

**Created**: 2025-11-12
**Last Updated**: 2025-11-12
**Status**: Active Development (Phase 1)
