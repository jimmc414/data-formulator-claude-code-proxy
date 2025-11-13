# Implementation Guide: Claude Code as Data Formulator Proxy

## Document Control

**Version:** 1.0  
**Status:** Implementation Ready  
**Date:** November 2025  
**Audience:** Software Engineers implementing the system

---

## TABLE OF CONTENTS

1. Implementation Overview
2. Prerequisites & Environment Setup
3. Project Structure
4. Phase 1: Core Infrastructure Setup
5. Phase 2: CLI Process Pool Implementation
6. Phase 3: Custom LiteLLM Provider
7. Phase 4: Conversation Manager
8. Phase 5: Data Formulator Client
9. Phase 6: Integration & Testing
10. Phase 7: Deployment Setup
11. Configuration Management
12. Testing Guide
13. Troubleshooting
14. Operational Procedures

---

## 1. IMPLEMENTATION OVERVIEW

### 1.1 Implementation Strategy

**Approach:** Bottom-up incremental development
- Build foundational components first (CLI pool, LiteLLM provider)
- Test each component independently
- Integrate progressively
- Deploy and validate

**Timeline:** 10 weeks (2 developers)
- Week 1-2: Infrastructure and CLI pool
- Week 3-4: Custom LiteLLM provider
- Week 5-6: Conversation manager
- Week 7-8: Integration and testing
- Week 9-10: Deployment and documentation

**Development Environment:**
- Linux (Ubuntu 22.04+) or macOS (13.0+)
- Python 3.11+
- Node.js 18+
- 8 GB RAM minimum
- 4 CPU cores recommended

### 1.2 Success Criteria

**Functional:**
- [ ] User can load CSV and request visualization in natural language
- [ ] System generates appropriate chart types automatically
- [ ] Multi-turn conversations work with context preservation
- [ ] All transformations execute through Claude Code CLI
- [ ] Fallback to API works when CLI unavailable

**Performance:**
- [ ] Simple requests complete in <5 seconds
- [ ] 4 concurrent users supported
- [ ] Process pool maintains 4 healthy workers

**Quality:**
- [ ] 80%+ unit test coverage
- [ ] All integration tests pass
- [ ] No memory leaks over 1-hour session
- [ ] Error recovery works for all failure modes

---

## 2. PREREQUISITES & ENVIRONMENT SETUP

### 2.1 System Requirements

**Operating System:**
```bash
# Ubuntu/Debian
cat /etc/os-release  # Should show Ubuntu 22.04 or newer

# macOS
sw_vers  # Should show 13.0 or newer
```

**Python 3.11+:**
```bash
python3 --version  # Should be 3.11.0 or newer

# If not installed:
# Ubuntu
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# macOS (using Homebrew)
brew install python@3.11
```

**Node.js 18+:**
```bash
node --version  # Should be v18.0.0 or newer

# If not installed:
# Ubuntu
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# macOS
brew install node@18
```

**Git:**
```bash
git --version

# If not installed:
# Ubuntu
sudo apt install git

# macOS
brew install git
```

### 2.2 Claude Code CLI Setup

**Install Claude Code CLI:**
```bash
# Install globally
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
# Should output: claude-code version 1.x.x

# Authenticate
claude auth
# Follow prompts to sign in with your Anthropic account
```

**Verify Authentication:**
```bash
# Test CLI
echo "Hello, can you respond?" | claude

# Should get a response from Claude
```

**Configure Claude Code:**
```bash
# Set default model
claude config set model claude-sonnet-4-20250514

# Set max tokens
claude config set max-tokens 4096

# Verify configuration
claude config list
```

### 2.3 Data Formulator Setup

**Clone Data Formulator:**
```bash
cd ~/projects
git clone https://github.com/microsoft/data-formulator.git
cd data-formulator

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -m pytest tests/  # Should pass existing tests
```

**Configure Data Formulator:**
```bash
# Copy template
cp api-keys.env.template api-keys.env

# Edit api-keys.env
nano api-keys.env
```

```env
# api-keys.env
OPENAI_ENABLED=false
ANTHROPIC_ENABLED=true
ANTHROPIC_API_KEY=sk-ant-placeholder  # Will be overridden by custom provider
ANTHROPIC_MODELS=claude-sonnet-4-20250514
```

**Start Data Formulator Backend:**
```bash
# In data-formulator directory
python -m data_formulator.app

# Should see:
# * Running on http://127.0.0.1:5000
# * Debug mode: off
```

**Test Data Formulator:**
```bash
# In another terminal
curl http://localhost:5000/health
# Should return: {"status": "healthy"}
```

### 2.4 Project Setup

**Create Project Directory:**
```bash
mkdir -p ~/projects/claude-data-formulator-proxy
cd ~/projects/claude-data-formulator-proxy

# Initialize git
git init

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
```

**Install Dependencies:**
```bash
# Create requirements.txt
cat > requirements.txt << 'EOF'
# Core dependencies
anthropic>=0.30.0
litellm>=1.0.0
httpx>=0.27.0
pydantic>=2.0.0
python-dotenv>=1.0.0

# Async support
asyncio>=3.4.3
aiofiles>=23.0.0

# Logging
structlog>=24.0.0

# Testing
pytest>=8.0.0
pytest-asyncio>=0.23.0
pytest-cov>=4.1.0
pytest-mock>=3.12.0

# Code quality
ruff>=0.5.0
black>=24.0.0
mypy>=1.10.0

# Monitoring (optional)
prometheus-client>=0.20.0
EOF

pip install -r requirements.txt
```

**Create .gitignore:**
```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
*.egg-info/
dist/
build/

# Environment
.env
api-keys.env
*.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log
logs/

# Testing
.coverage
.pytest_cache/
htmlcov/

# OS
.DS_Store
Thumbs.db
EOF
```

---

## 3. PROJECT STRUCTURE

### 3.1 Directory Layout

```
claude-data-formulator-proxy/
├── src/
│   ├── __init__.py
│   ├── cli_pool/
│   │   ├── __init__.py
│   │   ├── manager.py           # CLI Process Pool Manager
│   │   ├── process.py           # Individual CLI Process
│   │   └── health.py            # Health monitoring
│   ├── provider/
│   │   ├── __init__.py
│   │   ├── litellm_provider.py  # Custom LiteLLM Provider
│   │   └── translator.py        # Format translation
│   ├── conversation/
│   │   ├── __init__.py
│   │   ├── manager.py           # Conversation Manager
│   │   ├── intent_parser.py     # Intent understanding
│   │   ├── context.py           # Context management
│   │   └── interpreter.py       # Response interpretation
│   ├── client/
│   │   ├── __init__.py
│   │   └── data_formulator.py   # Data Formulator API Client
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration management
│   │   ├── logging.py           # Structured logging
│   │   └── errors.py            # Custom exceptions
│   └── main.py                  # Entry point
├── tests/
│   ├── __init__.py
│   ├── test_cli_pool.py
│   ├── test_provider.py
│   ├── test_conversation.py
│   ├── test_client.py
│   └── integration/
│       ├── __init__.py
│       └── test_end_to_end.py
├── config/
│   ├── config.yaml              # Main configuration
│   └── config.example.yaml      # Template
├── scripts/
│   ├── start.sh                 # Startup script
│   ├── stop.sh                  # Shutdown script
│   └── health_check.sh          # Health verification
├── docs/
│   ├── architecture.md          # Reference to this doc
│   └── api.md                   # API documentation
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .env.example
├── .gitignore
├── README.md
└── setup.py
```

### 3.2 Create Directory Structure

```bash
# Create all directories
mkdir -p src/{cli_pool,provider,conversation,client,utils}
mkdir -p tests/integration
mkdir -p config scripts docs

# Create __init__.py files
touch src/__init__.py
touch src/{cli_pool,provider,conversation,client,utils}/__init__.py
touch tests/__init__.py tests/integration/__init__.py

# Create main files (empty for now)
touch src/main.py
touch src/cli_pool/{manager.py,process.py,health.py}
touch src/provider/{litellm_provider.py,translator.py}
touch src/conversation/{manager.py,intent_parser.py,context.py,interpreter.py}
touch src/client/data_formulator.py
touch src/utils/{config.py,logging.py,errors.py}
```

---

## 4. PHASE 1: CORE INFRASTRUCTURE SETUP

### 4.1 Configuration Management

**File: `src/utils/config.py`**

```python
"""
Configuration management using Pydantic for validation.
"""
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from pydantic_settings import BaseSettings
import yaml
from pathlib import Path


class CLIPoolConfig(BaseModel):
    """CLI Process Pool configuration."""
    pool_size: int = Field(default=4, ge=1, le=16)
    timeout: int = Field(default=30, ge=5, le=300)
    model: str = Field(default="claude-sonnet-4-20250514")
    max_tokens: int = Field(default=4096, ge=256, le=8192)
    health_check_interval: int = Field(default=60, ge=10)
    max_retries: int = Field(default=2, ge=0, le=5)


class DataFormulatorConfig(BaseModel):
    """Data Formulator backend configuration."""
    base_url: str = Field(default="http://localhost:5000")
    timeout: int = Field(default=30)
    max_connections: int = Field(default=5)
    retry_attempts: int = Field(default=3)


class FallbackConfig(BaseModel):
    """Fallback to Anthropic API configuration."""
    enabled: bool = Field(default=True)
    api_key: Optional[str] = Field(default=None)
    failure_threshold: int = Field(default=5)
    reset_timeout: int = Field(default=60)


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field(default="INFO")
    format: str = Field(default="json")
    file: Optional[str] = Field(default="logs/app.log")
    max_size_mb: int = Field(default=100)


class MonitoringConfig(BaseModel):
    """Monitoring and metrics configuration."""
    enabled: bool = Field(default=True)
    port: int = Field(default=9090)
    path: str = Field(default="/metrics")


class Config(BaseSettings):
    """Main application configuration."""
    
    # Environment
    environment: str = Field(default="development")
    debug: bool = Field(default=False)
    
    # Components
    cli_pool: CLIPoolConfig = Field(default_factory=CLIPoolConfig)
    data_formulator: DataFormulatorConfig = Field(default_factory=DataFormulatorConfig)
    fallback: FallbackConfig = Field(default_factory=FallbackConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    
    # Session management
    session_timeout_minutes: int = Field(default=30)
    max_dataset_rows: int = Field(default=100000)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"
    
    @classmethod
    def from_yaml(cls, path: Path) -> "Config":
        """Load configuration from YAML file."""
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)
    
    @validator("environment")
    def validate_environment(cls, v):
        """Validate environment is valid."""
        allowed = ["development", "staging", "production"]
        if v not in allowed:
            raise ValueError(f"Environment must be one of {allowed}")
        return v


# Global config instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get or create global configuration instance."""
    global _config
    if _config is None:
        # Try to load from YAML first
        config_path = Path("config/config.yaml")
        if config_path.exists():
            _config = Config.from_yaml(config_path)
        else:
            # Fall back to environment variables
            _config = Config()
    return _config


def reload_config():
    """Reload configuration (useful for testing)."""
    global _config
    _config = None
    return get_config()
```

**File: `config/config.example.yaml`**

```yaml
# Example configuration - copy to config.yaml and customize

environment: development
debug: true

cli_pool:
  pool_size: 4
  timeout: 30
  model: claude-sonnet-4-20250514
  max_tokens: 4096
  health_check_interval: 60
  max_retries: 2

data_formulator:
  base_url: http://localhost:5000
  timeout: 30
  max_connections: 5
  retry_attempts: 3

fallback:
  enabled: true
  api_key: null  # Set via FALLBACK__API_KEY env var
  failure_threshold: 5
  reset_timeout: 60

logging:
  level: INFO
  format: json
  file: logs/app.log
  max_size_mb: 100

monitoring:
  enabled: true
  port: 9090
  path: /metrics

session_timeout_minutes: 30
max_dataset_rows: 100000
```

**Create config file:**
```bash
cp config/config.example.yaml config/config.yaml
```

### 4.2 Logging Setup

**File: `src/utils/logging.py`**

```python
"""
Structured logging setup using structlog.
"""
import structlog
import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    format_type: str = "json"
) -> None:
    """
    Configure structured logging.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional file path for log output
        format_type: 'json' or 'console'
    """
    # Convert string level to logging constant
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create logs directory if needed
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )
    
    # Add file handler if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        logging.getLogger().addHandler(file_handler)
    
    # Configure structlog
    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="iso"),
    ]
    
    if format_type == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer())
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """Get a logger instance for a module."""
    return structlog.get_logger(name)
```

### 4.3 Custom Exceptions

**File: `src/utils/errors.py`**

```python
"""
Custom exception classes for error handling.
"""


class ProxyError(Exception):
    """Base exception for all proxy errors."""
    pass


class CLIError(ProxyError):
    """Errors related to Claude Code CLI."""
    pass


class CLIProcessError(CLIError):
    """CLI process crashed or failed."""
    pass


class CLITimeoutError(CLIError):
    """CLI request exceeded timeout."""
    pass


class CLIAuthenticationError(CLIError):
    """CLI authentication failed."""
    pass


class DataFormulatorError(ProxyError):
    """Errors related to Data Formulator backend."""
    pass


class DataFormulatorAPIError(DataFormulatorError):
    """Data Formulator API call failed."""
    pass


class TransformationError(DataFormulatorError):
    """Data transformation execution failed."""
    pass


class ConversationError(ProxyError):
    """Errors in conversation management."""
    pass


class IntentParsingError(ConversationError):
    """Failed to parse user intent."""
    pass


class ContextError(ConversationError):
    """Error in context management."""
    pass


class ConfigurationError(ProxyError):
    """Configuration validation or loading error."""
    pass


class CircuitBreakerOpen(ProxyError):
    """Circuit breaker is open, rejecting requests."""
    pass
```

---

## 5. PHASE 2: CLI PROCESS POOL IMPLEMENTATION

### 5.1 Individual CLI Process

**File: `src/cli_pool/process.py`**

```python
"""
Individual Claude Code CLI process management.
"""
import asyncio
import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from subprocess import Popen, PIPE, STDOUT
import structlog

from ..utils.errors import CLIProcessError, CLITimeoutError


logger = structlog.get_logger(__name__)


class CLIProcess:
    """
    Manages a single Claude Code CLI subprocess.
    """
    
    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        timeout: int = 30
    ):
        self.process_id = str(uuid.uuid4())
        self.model = model
        self.max_tokens = max_tokens
        self.timeout = timeout
        
        self.process: Optional[Popen] = None
        self.status = "uninitialized"  # uninitialized, ready, busy, failed
        self.current_request_id: Optional[str] = None
        self.total_requests = 0
        self.total_failures = 0
        self.created_at = datetime.utcnow()
        self.last_used_at: Optional[datetime] = None
        
        self._logger = logger.bind(process_id=self.process_id)
    
    async def start(self) -> None:
        """Start the CLI subprocess."""
        try:
            self._logger.info("Starting CLI process")
            
            # Start subprocess
            self.process = Popen(
                [
                    "claude",
                    "--model", self.model,
                ],
                stdin=PIPE,
                stdout=PIPE,
                stderr=STDOUT,
                text=True,
                bufsize=1
            )
            
            # Wait for ready signal (or timeout)
            await asyncio.sleep(0.5)  # Give process time to start
            
            # Test with simple prompt
            test_response = await self._execute_internal("Hello", timeout=5)
            if test_response:
                self.status = "ready"
                self._logger.info("CLI process ready")
            else:
                raise CLIProcessError("Process started but not responding")
                
        except Exception as e:
            self.status = "failed"
            self._logger.error("Failed to start CLI process", error=str(e))
            raise CLIProcessError(f"Failed to start CLI process: {e}")
    
    async def execute(
        self,
        prompt: str,
        timeout: Optional[int] = None
    ) -> str:
        """
        Execute a completion request.
        
        Args:
            prompt: The prompt to send to Claude
            timeout: Optional timeout override
            
        Returns:
            Response text from Claude
            
        Raises:
            CLIProcessError: If process is not ready or failed
            CLITimeoutError: If request times out
        """
        if self.status != "ready":
            raise CLIProcessError(f"Process not ready (status: {self.status})")
        
        request_id = str(uuid.uuid4())
        self.current_request_id = request_id
        self.status = "busy"
        
        timeout = timeout or self.timeout
        
        try:
            self._logger.debug(
                "Executing request",
                request_id=request_id,
                prompt_length=len(prompt)
            )
            
            response = await asyncio.wait_for(
                self._execute_internal(prompt, timeout),
                timeout=timeout
            )
            
            self.total_requests += 1
            self.last_used_at = datetime.utcnow()
            self.status = "ready"
            self.current_request_id = None
            
            self._logger.debug(
                "Request completed",
                request_id=request_id,
                response_length=len(response)
            )
            
            return response
            
        except asyncio.TimeoutError:
            self.total_failures += 1
            self.status = "failed"
            self._logger.error("Request timeout", request_id=request_id)
            raise CLITimeoutError(f"Request {request_id} exceeded timeout {timeout}s")
            
        except Exception as e:
            self.total_failures += 1
            self.status = "failed"
            self._logger.error("Request failed", request_id=request_id, error=str(e))
            raise CLIProcessError(f"Request failed: {e}")
    
    async def _execute_internal(self, prompt: str, timeout: int) -> str:
        """
        Internal method to execute prompt on subprocess.
        
        Uses newline-delimited protocol with special markers.
        """
        if not self.process or self.process.poll() is not None:
            raise CLIProcessError("Process not running")
        
        try:
            # Write prompt
            self.process.stdin.write(f"{prompt}\n")
            self.process.stdin.write("__END__\n")
            self.process.stdin.flush()
            
            # Read response
            response_lines = []
            start_time = asyncio.get_event_loop().time()
            
            while True:
                # Check timeout
                if asyncio.get_event_loop().time() - start_time > timeout:
                    raise asyncio.TimeoutError()
                
                # Read line (non-blocking)
                line = await asyncio.get_event_loop().run_in_executor(
                    None,
                    self.process.stdout.readline
                )
                
                if not line:
                    # EOF reached
                    break
                
                line = line.strip()
                
                # Check for end marker
                if "__END__" in line or not line:
                    break
                
                response_lines.append(line)
            
            return "\n".join(response_lines)
            
        except Exception as e:
            self._logger.error("Internal execution error", error=str(e))
            raise
    
    async def health_check(self) -> bool:
        """
        Perform health check on process.
        
        Returns:
            True if healthy, False otherwise
        """
        if self.status == "failed":
            return False
        
        if not self.process or self.process.poll() is not None:
            self.status = "failed"
            return False
        
        try:
            # Quick health ping
            response = await asyncio.wait_for(
                self._execute_internal("ping", timeout=5),
                timeout=5
            )
            return bool(response)
        except Exception as e:
            self._logger.warning("Health check failed", error=str(e))
            self.status = "failed"
            return False
    
    def terminate(self) -> None:
        """Gracefully terminate the CLI process."""
        if self.process:
            self._logger.info("Terminating CLI process")
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except Exception as e:
                self._logger.warning("Error during termination", error=str(e))
                try:
                    self.process.kill()
                except:
                    pass
        
        self.status = "terminated"
    
    def get_stats(self) -> Dict[str, Any]:
        """Get process statistics."""
        uptime = (datetime.utcnow() - self.created_at).total_seconds()
        
        return {
            "process_id": self.process_id,
            "status": self.status,
            "model": self.model,
            "total_requests": self.total_requests,
            "total_failures": self.total_failures,
            "uptime_seconds": uptime,
            "last_used_at": self.last_used_at.isoformat() if self.last_used_at else None
        }
```

### 5.2 CLI Process Pool Manager

**File: `src/cli_pool/manager.py`**

```python
"""
CLI Process Pool Manager - manages collection of CLI workers.
"""
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import structlog

from .process import CLIProcess
from ..utils.config import CLIPoolConfig
from ..utils.errors import CLIError, CLIProcessError


logger = structlog.get_logger(__name__)


class CLIPoolManager:
    """
    Manages a pool of Claude Code CLI processes.
    """
    
    def __init__(self, config: CLIPoolConfig):
        self.config = config
        self.processes: List[CLIProcess] = []
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=20)
        self.available: asyncio.Queue = asyncio.Queue()
        self.health_check_task: Optional[asyncio.Task] = None
        self._initialized = False
        
        self._logger = logger.bind(component="cli_pool_manager")
    
    async def initialize(self) -> None:
        """Initialize the process pool."""
        if self._initialized:
            return
        
        self._logger.info(
            "Initializing CLI process pool",
            pool_size=self.config.pool_size
        )
        
        # Start all workers
        for i in range(self.config.pool_size):
            try:
                process = CLIProcess(
                    model=self.config.model,
                    max_tokens=self.config.max_tokens,
                    timeout=self.config.timeout
                )
                await process.start()
                self.processes.append(process)
                await self.available.put(process)
                
                self._logger.info(
                    "CLI worker started",
                    worker_num=i+1,
                    process_id=process.process_id
                )
            except Exception as e:
                self._logger.error(
                    "Failed to start worker",
                    worker_num=i+1,
                    error=str(e)
                )
                # Continue with remaining workers
        
        if len(self.processes) == 0:
            raise CLIError("Failed to start any CLI workers")
        
        # Start health check background task
        self.health_check_task = asyncio.create_task(self._health_check_loop())
        
        self._initialized = True
        self._logger.info(
            "CLI process pool initialized",
            active_workers=len(self.processes)
        )
    
    async def execute(self, prompt: str, timeout: Optional[int] = None) -> str:
        """
        Execute a completion request using an available worker.
        
        Args:
            prompt: The prompt to send
            timeout: Optional timeout override
            
        Returns:
            Response from Claude
            
        Raises:
            CLIError: If no workers available or request fails
        """
        if not self._initialized:
            raise CLIError("Pool not initialized")
        
        # Get available worker (wait if all busy)
        process = await self.available.get()
        
        try:
            response = await process.execute(prompt, timeout)
            return response
        finally:
            # Return worker to pool if still healthy
            if process.status == "ready":
                await self.available.put(process)
            else:
                # Worker failed, spawn replacement
                self._logger.warning(
                    "Worker failed, spawning replacement",
                    process_id=process.process_id
                )
                asyncio.create_task(self._replace_worker(process))
    
    async def _replace_worker(self, failed_process: CLIProcess) -> None:
        """Replace a failed worker with a new one."""
        try:
            # Terminate old process
            failed_process.terminate()
            
            # Remove from pool
            self.processes.remove(failed_process)
            
            # Start new process
            new_process = CLIProcess(
                model=self.config.model,
                max_tokens=self.config.max_tokens,
                timeout=self.config.timeout
            )
            await new_process.start()
            
            self.processes.append(new_process)
            await self.available.put(new_process)
            
            self._logger.info(
                "Worker replaced",
                old_id=failed_process.process_id,
                new_id=new_process.process_id
            )
        except Exception as e:
            self._logger.error("Failed to replace worker", error=str(e))
    
    async def _health_check_loop(self) -> None:
        """Background task for periodic health checks."""
        while True:
            try:
                await asyncio.sleep(self.config.health_check_interval)
                
                self._logger.debug("Running health checks")
                
                for process in self.processes:
                    if process.status != "busy":
                        healthy = await process.health_check()
                        
                        if not healthy:
                            self._logger.warning(
                                "Health check failed, replacing worker",
                                process_id=process.process_id
                            )
                            asyncio.create_task(self._replace_worker(process))
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error("Health check loop error", error=str(e))
    
    async def shutdown(self) -> None:
        """Gracefully shutdown the pool."""
        self._logger.info("Shutting down CLI process pool")
        
        # Cancel health check
        if self.health_check_task:
            self.health_check_task.cancel()
            try:
                await self.health_check_task
            except asyncio.CancelledError:
                pass
        
        # Terminate all processes
        for process in self.processes:
            process.terminate()
        
        self._initialized = False
        self._logger.info("CLI process pool shutdown complete")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pool statistics."""
        total_requests = sum(p.total_requests for p in self.processes)
        total_failures = sum(p.total_failures for p in self.processes)
        
        return {
            "pool_size": len(self.processes),
            "available_workers": self.available.qsize(),
            "busy_workers": len(self.processes) - self.available.qsize(),
            "queue_depth": self.queue.qsize(),
            "total_requests": total_requests,
            "total_failures": total_failures,
            "failure_rate": total_failures / max(total_requests, 1),
            "workers": [p.get_stats() for p in self.processes]
        }
```

### 5.3 Testing CLI Pool

**File: `tests/test_cli_pool.py`**

```python
"""
Unit tests for CLI Process Pool.
"""
import pytest
import asyncio
from src.cli_pool.process import CLIProcess
from src.cli_pool.manager import CLIPoolManager
from src.utils.config import CLIPoolConfig
from src.utils.errors import CLIProcessError, CLITimeoutError


@pytest.mark.asyncio
async def test_cli_process_start():
    """Test starting a CLI process."""
    process = CLIProcess()
    await process.start()
    
    assert process.status == "ready"
    assert process.process is not None
    
    process.terminate()


@pytest.mark.asyncio
async def test_cli_process_execute():
    """Test executing a request on CLI process."""
    process = CLIProcess(timeout=10)
    await process.start()
    
    response = await process.execute("What is 2+2?")
    
    assert response
    assert "4" in response or "four" in response.lower()
    assert process.total_requests == 1
    
    process.terminate()


@pytest.mark.asyncio
async def test_cli_process_timeout():
    """Test request timeout handling."""
    process = CLIProcess(timeout=1)
    await process.start()
    
    with pytest.raises(CLITimeoutError):
        # Very long prompt that will timeout
        await process.execute("Explain quantum physics in 10000 words", timeout=1)
    
    assert process.status == "failed"
    process.terminate()


@pytest.mark.asyncio
async def test_cli_pool_initialization():
    """Test pool initialization."""
    config = CLIPoolConfig(pool_size=2)
    pool = CLIPoolManager(config)
    
    await pool.initialize()
    
    assert len(pool.processes) == 2
    assert pool.available.qsize() == 2
    
    await pool.shutdown()


@pytest.mark.asyncio
async def test_cli_pool_execute():
    """Test executing through pool."""
    config = CLIPoolConfig(pool_size=2)
    pool = CLIPoolManager(config)
    await pool.initialize()
    
    response = await pool.execute("Say hello")
    
    assert response
    assert "hello" in response.lower()
    
    await pool.shutdown()


@pytest.mark.asyncio
async def test_cli_pool_concurrency():
    """Test concurrent requests through pool."""
    config = CLIPoolConfig(pool_size=2)
    pool = CLIPoolManager(config)
    await pool.initialize()
    
    # Execute 4 requests concurrently (pool size = 2)
    tasks = [
        pool.execute(f"What is {i}+{i}?")
        for i in range(4)
    ]
    
    responses = await asyncio.gather(*tasks)
    
    assert len(responses) == 4
    assert all(r for r in responses)
    
    await pool.shutdown()


@pytest.mark.asyncio
async def test_cli_pool_worker_replacement():
    """Test automatic worker replacement on failure."""
    config = CLIPoolConfig(pool_size=2, health_check_interval=2)
    pool = CLIPoolManager(config)
    await pool.initialize()
    
    # Manually fail a worker
    worker = pool.processes[0]
    worker.status = "failed"
    worker.process.terminate()
    
    # Wait for health check to detect and replace
    await asyncio.sleep(3)
    
    # Should still have 2 workers
    assert len(pool.processes) == 2
    assert all(p.status != "failed" for p in pool.processes)
    
    await pool.shutdown()
```

**Run tests:**
```bash
pytest tests/test_cli_pool.py -v
```

---

## 6. PHASE 3: CUSTOM LITELLM PROVIDER

### 6.1 Format Translator

**File: `src/provider/translator.py`**

```python
"""
Translation between LiteLLM format and Claude CLI format.
"""
from typing import List, Dict, Any, Optional
import structlog


logger = structlog.get_logger(__name__)


class FormatTranslator:
    """Translates between LiteLLM and CLI formats."""
    
    @staticmethod
    def litellm_to_cli_prompt(messages: List[Dict[str, str]]) -> str:
        """
        Convert LiteLLM messages format to CLI prompt string.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Returns:
            Formatted prompt string for CLI
        """
        prompt_parts = []
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                prompt_parts.append(f"System: {content}")
            elif role == "user":
                prompt_parts.append(f"User: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")
        
        return "\n\n".join(prompt_parts)
    
    @staticmethod
    def cli_to_litellm_response(
        content: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int
    ) -> Dict[str, Any]:
        """
        Convert CLI response to LiteLLM ModelResponse format.
        
        Args:
            content: Response text from CLI
            model: Model name
            prompt_tokens: Estimated prompt tokens
            completion_tokens: Estimated completion tokens
            
        Returns:
            Dict in ModelResponse format
        """
        import time
        
        return {
            "id": f"cli-{hash(content) % 100000000}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": content
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            }
        }
    
    @staticmethod
    def estimate_tokens(text: str) -> int:
        """
        Estimate token count (rough approximation: 4 chars ≈ 1 token).
        
        Args:
            text: Input text
            
        Returns:
            Estimated token count
        """
        return len(text) // 4
```

### 6.2 Custom LiteLLM Provider

**File: `src/provider/litellm_provider.py`**

```python
"""
Custom LiteLLM provider for Claude Code CLI.
"""
from typing import List, Dict, Any, Optional
import asyncio
import structlog
import litellm
from litellm.types.utils import ModelResponse

from .translator import FormatTranslator
from ..cli_pool.manager import CLIPoolManager
from ..utils.errors import CLIError
from ..utils.config import CLIPoolConfig


logger = structlog.get_logger(__name__)


class ClaudeCliProvider:
    """
    Custom LiteLLM provider that routes requests to Claude Code CLI.
    """
    
    def __init__(self, cli_pool: CLIPoolManager):
        self.cli_pool = cli_pool
        self.translator = FormatTranslator()
        self._logger = logger.bind(component="claude_cli_provider")
    
    async def acompletion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Async completion method compatible with LiteLLM.
        
        Args:
            model: Model name (e.g., "claude-cli/claude-sonnet-4-20250514")
            messages: List of message dicts
            api_key: Ignored (CLI uses own auth)
            api_base: Ignored
            max_tokens: Maximum tokens to generate
            temperature: Ignored (CLI doesn't support)
            **kwargs: Additional args (ignored)
            
        Returns:
            ModelResponse object
            
        Raises:
            CLIError: If execution fails
        """
        self._logger.debug(
            "Processing completion request",
            model=model,
            num_messages=len(messages)
        )
        
        try:
            # Translate messages to CLI prompt format
            prompt = self.translator.litellm_to_cli_prompt(messages)
            
            # Execute on CLI pool
            timeout = kwargs.get("timeout", 30)
            response_text = await self.cli_pool.execute(prompt, timeout=timeout)
            
            # Estimate tokens
            prompt_tokens = self.translator.estimate_tokens(prompt)
            completion_tokens = self.translator.estimate_tokens(response_text)
            
            # Translate back to LiteLLM format
            response_dict = self.translator.cli_to_litellm_response(
                content=response_text,
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens
            )
            
            # Convert to ModelResponse object
            from litellm.types.utils import Choices, Message
            
            model_response = ModelResponse(
                id=response_dict["id"],
                choices=[
                    Choices(
                        finish_reason="stop",
                        index=0,
                        message=Message(
                            content=response_text,
                            role="assistant"
                        )
                    )
                ],
                created=response_dict["created"],
                model=model,
                object="chat.completion",
                usage=response_dict["usage"]
            )
            
            self._logger.debug(
                "Completion successful",
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens
            )
            
            return model_response
            
        except Exception as e:
            self._logger.error("Completion failed", error=str(e))
            raise CLIError(f"CLI completion failed: {e}")


# Global provider instance
_cli_provider: Optional[ClaudeCliProvider] = None


def initialize_provider(config: CLIPoolConfig) -> ClaudeCliProvider:
    """
    Initialize the global CLI provider.
    
    Args:
        config: CLI pool configuration
        
    Returns:
        Initialized provider instance
    """
    global _cli_provider
    
    if _cli_provider is None:
        logger.info("Initializing Claude CLI provider")
        
        # Create and initialize CLI pool
        cli_pool = CLIPoolManager(config)
        asyncio.get_event_loop().run_until_complete(cli_pool.initialize())
        
        # Create provider
        _cli_provider = ClaudeCliProvider(cli_pool)
        
        logger.info("Claude CLI provider initialized")
    
    return _cli_provider


def get_provider() -> ClaudeCliProvider:
    """Get the global CLI provider instance."""
    if _cli_provider is None:
        raise RuntimeError("Provider not initialized. Call initialize_provider() first.")
    return _cli_provider


async def custom_acompletion(*args, **kwargs):
    """
    Custom completion function that routes to CLI provider for claude-cli/* models.
    
    This function should be registered with LiteLLM to intercept calls.
    """
    model = kwargs.get("model", "")
    
    # Route to CLI provider if model starts with claude-cli/
    if model.startswith("claude-cli/"):
        provider = get_provider()
        return await provider.acompletion(*args, **kwargs)
    
    # Otherwise use standard LiteLLM
    return await litellm.acompletion(*args, **kwargs)


def register_provider():
    """
    Register the custom provider with LiteLLM.
    
    This modifies LiteLLM's completion function to route claude-cli/* models
    to our custom provider.
    """
    logger.info("Registering custom LiteLLM provider")
    
    # Store original function
    original_acompletion = litellm.acompletion
    
    # Replace with custom router
    litellm.acompletion = custom_acompletion
    
    # Also store reference to original for fallback
    litellm._original_acompletion = original_acompletion
    
    logger.info("Custom provider registered")
```

### 6.3 Testing Custom Provider

**File: `tests/test_provider.py`**

```python
"""
Unit tests for custom LiteLLM provider.
"""
import pytest
import asyncio
from src.provider.translator import FormatTranslator
from src.provider.litellm_provider import ClaudeCliProvider
from src.cli_pool.manager import CLIPoolManager
from src.utils.config import CLIPoolConfig


def test_format_translator_messages_to_prompt():
    """Test message format translation."""
    messages = [
        {"role": "system", "content": "You are helpful."},
        {"role": "user", "content": "Hello!"}
    ]
    
    prompt = FormatTranslator.litellm_to_cli_prompt(messages)
    
    assert "System: You are helpful." in prompt
    assert "User: Hello!" in prompt


def test_format_translator_estimate_tokens():
    """Test token estimation."""
    text = "Hello, world!"  # 13 chars
    tokens = FormatTranslator.estimate_tokens(text)
    
    assert tokens == 3  # 13 // 4 = 3


@pytest.mark.asyncio
async def test_cli_provider_completion():
    """Test completion through custom provider."""
    config = CLIPoolConfig(pool_size=1)
    cli_pool = CLIPoolManager(config)
    await cli_pool.initialize()
    
    provider = ClaudeCliProvider(cli_pool)
    
    messages = [
        {"role": "user", "content": "What is 5+5?"}
    ]
    
    response = await provider.acompletion(
        model="claude-cli/claude-sonnet-4-20250514",
        messages=messages
    )
    
    assert response.choices[0].message.content
    assert "10" in response.choices[0].message.content or "ten" in response.choices[0].message.content.lower()
    
    await cli_pool.shutdown()


@pytest.mark.asyncio
async def test_cli_provider_multi_turn():
    """Test multi-turn conversation."""
    config = CLIPoolConfig(pool_size=1)
    cli_pool = CLIPoolManager(config)
    await cli_pool.initialize()
    
    provider = ClaudeCliProvider(cli_pool)
    
    messages = [
        {"role": "user", "content": "Remember the number 42."},
        {"role": "assistant", "content": "I'll remember 42."},
        {"role": "user", "content": "What number did I ask you to remember?"}
    ]
    
    response = await provider.acompletion(
        model="claude-cli/claude-sonnet-4-20250514",
        messages=messages
    )
    
    # Should recall 42
    assert "42" in response.choices[0].message.content
    
    await cli_pool.shutdown()
```

**Run tests:**
```bash
pytest tests/test_provider.py -v
```

---

## 7. PHASE 4: CONVERSATION MANAGER

### 7.1 Context Management

**File: `src/conversation/context.py`**

```python
"""
Conversation context management.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field
import uuid
import structlog


logger = structlog.get_logger(__name__)


@dataclass
class Message:
    """Single message in conversation."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DatasetMetadata:
    """Metadata about loaded dataset."""
    dataset_id: str
    name: str
    row_count: int
    columns: List[Dict[str, Any]]  # [{name, dtype, null_count, ...}]
    sample_rows: List[Dict[str, Any]]
    loaded_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Transformation:
    """Record of a data transformation."""
    step: int
    instruction: str
    code: str
    result_dataset_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)


class ConversationContext:
    """
    Maintains state for a conversation session.
    """
    
    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.created_at = datetime.utcnow()
        self.last_active = datetime.utcnow()
        
        self.messages: List[Message] = []
        self.current_dataset: Optional[DatasetMetadata] = None
        self.transformations: List[Transformation] = []
        self.active_visualizations: List[Dict[str, Any]] = []
        
        self._logger = logger.bind(session_id=self.session_id)
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to conversation history."""
        message = Message(role=role, content=content)
        self.messages.append(message)
        self.last_active = datetime.utcnow()
        
        self._logger.debug(
            "Message added",
            role=role,
            content_length=len(content)
        )
    
    def set_dataset(self, metadata: DatasetMetadata) -> None:
        """Set the current dataset."""
        self.current_dataset = metadata
        self.last_active = datetime.utcnow()
        
        self._logger.info(
            "Dataset set",
            dataset_id=metadata.dataset_id,
            name=metadata.name,
            rows=metadata.row_count
        )
    
    def add_transformation(self, transformation: Transformation) -> None:
        """Record a transformation."""
        self.transformations.append(transformation)
        self.last_active = datetime.utcnow()
        
        self._logger.info(
            "Transformation recorded",
            step=transformation.step,
            instruction=transformation.instruction[:50]
        )
    
    def get_context_summary(self) -> Dict[str, Any]:
        """
        Get summary of current context for LLM.
        
        Returns:
            Dict with dataset info, recent transformations, conversation history
        """
        summary = {
            "session_id": self.session_id,
            "dataset": None,
            "recent_transformations": [],
            "conversation_history": []
        }
        
        # Dataset info
        if self.current_dataset:
            summary["dataset"] = {
                "name": self.current_dataset.name,
                "rows": self.current_dataset.row_count,
                "columns": self.current_dataset.columns,
                "sample_rows": self.current_dataset.sample_rows[:3]  # First 3 rows
            }
        
        # Recent transformations (last 5)
        summary["recent_transformations"] = [
            {
                "step": t.step,
                "instruction": t.instruction,
                "code": t.code
            }
            for t in self.transformations[-5:]
        ]
        
        # Conversation history (last 10 messages)
        summary["conversation_history"] = [
            {
                "role": m.role,
                "content": m.content
            }
            for m in self.messages[-10:]
        ]
        
        return summary
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if session has expired due to inactivity."""
        elapsed = (datetime.utcnow() - self.last_active).total_seconds() / 60
        return elapsed > timeout_minutes
```

### 7.2 Intent Parser

**File: `src/conversation/intent_parser.py`**

```python
"""
Parse user intent from natural language.
"""
from typing import Dict, Any, List, Optional
from enum import Enum
import structlog


logger = structlog.get_logger(__name__)


class IntentType(Enum):
    """Types of user intents."""
    LOAD_DATA = "load_data"
    VISUALIZE = "visualize"
    TRANSFORM = "transform"
    FILTER = "filter"
    EXPLORE = "explore"
    MODIFY = "modify"
    CLARIFY = "clarify"
    UNKNOWN = "unknown"


class IntentParser:
    """
    Parse natural language user requests into structured intents.
    
    Uses Claude's native understanding - we don't need complex NLP here.
    """
    
    # Keywords for intent detection
    LOAD_KEYWORDS = ["load", "open", "import", "read", "upload"]
    VIZ_KEYWORDS = ["show", "display", "visualize", "plot", "chart", "graph"]
    TRANSFORM_KEYWORDS = ["calculate", "compute", "aggregate", "group", "sum"]
    FILTER_KEYWORDS = ["filter", "where", "only", "exclude", "select"]
    EXPLORE_KEYWORDS = ["what", "describe", "summarize", "info", "columns"]
    MODIFY_KEYWORDS = ["change", "modify", "update", "make it", "instead"]
    
    @classmethod
    def parse(cls, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parse user input into structured intent.
        
        Args:
            user_input: Raw user text
            context: Optional conversation context for reference resolution
            
        Returns:
            Dict with intent_type and parsed parameters
        """
        user_input_lower = user_input.lower()
        
        # Detect intent type
        intent_type = cls._detect_intent_type(user_input_lower)
        
        # Extract parameters based on intent
        intent = {
            "intent_type": intent_type.value,
            "raw_input": user_input,
            "parameters": {}
        }
        
        if intent_type == IntentType.LOAD_DATA:
            intent["parameters"] = cls._parse_load_intent(user_input)
        elif intent_type == IntentType.VISUALIZE:
            intent["parameters"] = cls._parse_visualize_intent(user_input, context)
        elif intent_type == IntentType.TRANSFORM:
            intent["parameters"] = cls._parse_transform_intent(user_input, context)
        elif intent_type == IntentType.FILTER:
            intent["parameters"] = cls._parse_filter_intent(user_input, context)
        elif intent_type == IntentType.EXPLORE:
            intent["parameters"] = cls._parse_explore_intent(user_input)
        
        logger.debug(
            "Intent parsed",
            intent_type=intent_type.value,
            has_context=context is not None
        )
        
        return intent
    
    @classmethod
    def _detect_intent_type(cls, text: str) -> IntentType:
        """Detect the type of intent from text."""
        # Check for keywords
        if any(kw in text for kw in cls.LOAD_KEYWORDS):
            return IntentType.LOAD_DATA
        elif any(kw in text for kw in cls.VIZ_KEYWORDS):
            return IntentType.VISUALIZE
        elif any(kw in text for kw in cls.TRANSFORM_KEYWORDS):
            return IntentType.TRANSFORM
        elif any(kw in text for kw in cls.FILTER_KEYWORDS):
            return IntentType.FILTER
        elif any(kw in text for kw in cls.EXPLORE_KEYWORDS):
            return IntentType.EXPLORE
        elif any(kw in text for kw in cls.MODIFY_KEYWORDS):
            return IntentType.MODIFY
        else:
            return IntentType.UNKNOWN
    
    @classmethod
    def _parse_load_intent(cls, text: str) -> Dict[str, Any]:
        """Parse data loading intent."""
        # Extract filename (simple pattern matching)
        import re
        filename_match = re.search(r'[\w-]+\.(?:csv|xlsx|json)', text)
        
        return {
            "filename": filename_match.group(0) if filename_match else None
        }
    
    @classmethod
    def _parse_visualize_intent(cls, text: str, context: Optional[Dict]) -> Dict[str, Any]:
        """Parse visualization intent."""
        params = {
            "chart_type": None,
            "fields": [],
            "aggregation": None
        }
        
        # Detect chart type
        if "bar" in text:
            params["chart_type"] = "bar"
        elif "line" in text:
            params["chart_type"] = "line"
        elif "scatter" in text:
            params["chart_type"] = "scatter"
        elif "pie" in text:
            params["chart_type"] = "pie"
        elif "trend" in text:
            params["chart_type"] = "line"  # Trends typically use line
        
        # Extract field mentions (if context available)
        if context and context.get("dataset"):
            columns = [col["name"] for col in context["dataset"]["columns"]]
            for col in columns:
                if col.lower() in text.lower():
                    params["fields"].append(col)
        
        return params
    
    @classmethod
    def _parse_transform_intent(cls, text: str, context: Optional[Dict]) -> Dict[str, Any]:
        """Parse transformation intent."""
        params = {
            "operation": None,
            "fields": [],
            "aggregation_type": None
        }
        
        # Detect operation
        if "group" in text or "by" in text:
            params["operation"] = "groupby"
        elif "sum" in text or "total" in text:
            params["operation"] = "aggregate"
            params["aggregation_type"] = "sum"
        elif "average" in text or "mean" in text:
            params["operation"] = "aggregate"
            params["aggregation_type"] = "mean"
        elif "count" in text:
            params["operation"] = "aggregate"
            params["aggregation_type"] = "count"
        
        return params
    
    @classmethod
    def _parse_filter_intent(cls, text: str, context: Optional[Dict]) -> Dict[str, Any]:
        """Parse filter intent."""
        params = {
            "conditions": [],
            "fields": []
        }
        
        # This is complex - in practice, we'll pass to Claude for code generation
        # Here we just extract basic info
        
        return params
    
    @classmethod
    def _parse_explore_intent(cls, text: str) -> Dict[str, Any]:
        """Parse exploration intent."""
        params = {
            "aspect": "general"
        }
        
        if "column" in text or "field" in text:
            params["aspect"] = "schema"
        elif "row" in text or "sample" in text:
            params["aspect"] = "sample"
        elif "type" in text:
            params["aspect"] = "types"
        
        return params
```

### 7.3 Conversation Manager

**File: `src/conversation/manager.py`**

```python
"""
Main conversation manager - orchestrates all components.
"""
from typing import Dict, Any, Optional
import asyncio
import structlog

from .context import ConversationContext, DatasetMetadata, Transformation
from .intent_parser import IntentParser, IntentType
from ..client.data_formulator import DataFormulatorClient
from ..provider.litellm_provider import get_provider
from ..utils.errors import ConversationError


logger = structlog.get_logger(__name__)


class ConversationManager:
    """
    Manages user conversation and orchestrates components.
    """
    
    def __init__(
        self,
        df_client: DataFormulatorClient,
        session_id: Optional[str] = None
    ):
        self.context = ConversationContext(session_id)
        self.df_client = df_client
        self.intent_parser = IntentParser()
        
        self._logger = logger.bind(session_id=self.context.session_id)
    
    async def process_message(self, user_message: str) -> str:
        """
        Process a user message and return response.
        
        Args:
            user_message: User's natural language input
            
        Returns:
            Assistant's response
        """
        self._logger.info("Processing message", message_length=len(user_message))
        
        # Add user message to context
        self.context.add_message("user", user_message)
        
        # Parse intent
        context_summary = self.context.get_context_summary()
        intent = self.intent_parser.parse(user_message, context_summary)
        
        self._logger.debug("Intent parsed", intent_type=intent["intent_type"])
        
        # Route based on intent
        try:
            if intent["intent_type"] == IntentType.LOAD_DATA.value:
                response = await self._handle_load_data(intent)
            elif intent["intent_type"] == IntentType.VISUALIZE.value:
                response = await self._handle_visualize(intent)
            elif intent["intent_type"] == IntentType.TRANSFORM.value:
                response = await self._handle_transform(intent)
            elif intent["intent_type"] == IntentType.FILTER.value:
                response = await self._handle_filter(intent)
            elif intent["intent_type"] == IntentType.EXPLORE.value:
                response = await self._handle_explore(intent)
            elif intent["intent_type"] == IntentType.MODIFY.value:
                response = await self._handle_modify(intent)
            else:
                response = await self._handle_unknown(intent)
            
            # Add assistant response to context
            self.context.add_message("assistant", response)
            
            return response
            
        except Exception as e:
            self._logger.error("Error processing message", error=str(e))
            error_response = f"I encountered an error: {str(e)}. Could you try rephrasing your request?"
            self.context.add_message("assistant", error_response)
            return error_response
    
    async def _handle_load_data(self, intent: Dict[str, Any]) -> str:
        """Handle data loading request."""
        filename = intent["parameters"].get("filename")
        
        if not filename:
            return "What dataset would you like to load? Please provide the filename."
        
        # Load data through Data Formulator
        result = await self.df_client.load_data(filename)
        
        # Store metadata in context
        metadata = DatasetMetadata(
            dataset_id=result["dataset_id"],
            name=filename,
            row_count=result["metadata"]["rows"],
            columns=result["metadata"]["schema"],
            sample_rows=result.get("sample", [])
        )
        self.context.set_dataset(metadata)
        
        # Generate response
        response = f"""Loaded dataset: {filename}
- {result['metadata']['rows']:,} rows
- {len(result['metadata']['schema'])} columns: {', '.join(c['name'] for c in result['metadata']['schema'][:5])}{'...' if len(result['metadata']['schema']) > 5 else ''}

What would you like to analyze?"""
        
        return response
    
    async def _handle_visualize(self, intent: Dict[str, Any]) -> str:
        """Handle visualization request."""
        if not self.context.current_dataset:
            return "Please load a dataset first before creating visualizations."
        
        # Build instruction for Data Formulator based on intent
        instruction = self._build_visualization_instruction(intent)
        
        # Call Data Formulator to generate visualization
        result = await self.df_client.visualize(
            dataset_id=self.context.current_dataset.dataset_id,
            instruction=instruction,
            context=self.context.get_context_summary()
        )
        
        # Interpret results and generate natural language response
        response = await self._interpret_visualization_result(result, intent)
        
        return response
    
    async def _handle_transform(self, intent: Dict[str, Any]) -> str:
        """Handle data transformation request."""
        if not self.context.current_dataset:
            return "Please load a dataset first before transforming data."
        
        # Build transformation instruction
        instruction = intent["raw_input"]
        
        # Call Data Formulator
        result = await self.df_client.transform(
            dataset_id=self.context.current_dataset.dataset_id,
            instruction=instruction,
            context=self.context.get_context_summary()
        )
        
        # Record transformation
        transformation = Transformation(
            step=len(self.context.transformations) + 1,
            instruction=instruction,
            code=result.get("code", ""),
            result_dataset_id=result["result_dataset_id"]
        )
        self.context.add_transformation(transformation)
        
        # Generate response
        response = f"""Transformation complete! Here's what I did:

```python
{result['code']}
```

The transformed dataset has {result['result_rows']} rows.

Would you like to visualize this data or apply another transformation?"""
        
        return response
    
    async def _handle_filter(self, intent: Dict[str, Any]) -> str:
        """Handle filtering request."""
        # Filtering is a type of transformation
        return await self._handle_transform(intent)
    
    async def _handle_explore(self, intent: Dict[str, Any]) -> str:
        """Handle exploration request."""
        if not self.context.current_dataset:
            return "Please load a dataset first."
        
        dataset = self.context.current_dataset
        
        if intent["parameters"]["aspect"] == "schema":
            # Describe columns
            col_descriptions = []
            for col in dataset.columns:
                col_descriptions.append(
                    f"- **{col['name']}**: {col['dtype']} ({col['null_count']} nulls, {col['unique_values']} unique values)"
                )
            
            return f"""Dataset columns:

{chr(10).join(col_descriptions)}

What would you like to analyze?"""
        
        elif intent["parameters"]["aspect"] == "sample":
            # Show sample rows
            import json
            sample_str = json.dumps(dataset.sample_rows[:5], indent=2)
            
            return f"""Here are the first 5 rows:

```json
{sample_str}
```

What would you like to do with this data?"""
        
        else:
            # General exploration
            return f"""Dataset: {dataset.name}
- {dataset.row_count:,} rows
- {len(dataset.columns)} columns

Type 'show me the columns' to see column details, or tell me what analysis you'd like to perform."""
    
    async def _handle_modify(self, intent: Dict[str, Any]) -> str:
        """Handle modification of previous visualization."""
        if not self.context.active_visualizations:
            return "There's no active visualization to modify. Please create a visualization first."
        
        # This would modify the most recent visualization
        # For now, we'll regenerate with new parameters
        return "I'll modify the visualization. " + await self._handle_visualize(intent)
    
    async def _handle_unknown(self, intent: Dict[str, Any]) -> str:
        """Handle unknown/unclear intent."""
        return """I'm not sure what you'd like me to do. Here are some things I can help with:

- **Load data**: "Load sales_data.csv"
- **Explore data**: "What columns are in the dataset?"
- **Visualize**: "Show me revenue by region"
- **Transform**: "Calculate total sales by month"
- **Filter**: "Only show data from 2024"

What would you like to do?"""
    
    def _build_visualization_instruction(self, intent: Dict[str, Any]) -> str:
        """Build instruction for Data Formulator based on parsed intent."""
        # Convert intent to natural language instruction for Data Formulator
        raw_input = intent["raw_input"]
        params = intent["parameters"]
        
        # Enhance with detected parameters
        instruction_parts = [raw_input]
        
        if params.get("chart_type"):
            instruction_parts.append(f"Use a {params['chart_type']} chart.")
        
        if params.get("fields"):
            instruction_parts.append(f"Focus on: {', '.join(params['fields'])}")
        
        return " ".join(instruction_parts)
    
    async def _interpret_visualization_result(
        self,
        result: Dict[str, Any],
        intent: Dict[str, Any]
    ) -> str:
        """
        Interpret visualization result and generate natural language response.
        
        This uses Claude to analyze the data and provide insights.
        """
        # Get CLI provider
        provider = get_provider()
        
        # Build analysis prompt
        analysis_prompt = f"""Based on this visualization result, provide a brief analysis:

Data: {result.get('summary', 'N/A')}
Chart type: {result.get('chart_type', 'N/A')}

Provide 2-3 key insights in natural language. Be specific with numbers."""
        
        # Get analysis from Claude
        analysis_response = await provider.acompletion(
            model="claude-cli/claude-sonnet-4-20250514",
            messages=[
                {"role": "user", "content": analysis_prompt}
            ]
        )
        
        insights = analysis_response.choices[0].message.content
        
        # Build final response
        response = f"""Here's your visualization:

{insights}

[Chart: {result.get('chart_url', 'visualization.html')}]

Would you like to explore this further or try a different visualization?"""
        
        return response
```

---

## 8. PHASE 5: DATA FORMULATOR CLIENT

**File: `src/client/data_formulator.py`**

```python
"""
Client for Data Formulator REST API.
"""
from typing import Dict, Any, Optional, List
import httpx
import asyncio
import structlog

from ..utils.config import DataFormulatorConfig
from ..utils.errors import DataFormulatorAPIError, TransformationError


logger = structlog.get_logger(__name__)


class DataFormulatorClient:
    """
    Async HTTP client for Data Formulator backend API.
    """
    
    def __init__(self, config: DataFormulatorConfig):
        self.config = config
        self.base_url = config.base_url.rstrip("/")
        
        # Create async HTTP client with connection pooling
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=config.timeout,
            limits=httpx.Limits(max_connections=config.max_connections)
        )
        
        self._logger = logger.bind(component="df_client")
    
    async def health_check(self) -> bool:
        """
        Check if Data Formulator backend is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            response = await self.client.get("/health")
            return response.status_code == 200
        except Exception as e:
            self._logger.warning("Health check failed", error=str(e))
            return False
    
    async def load_data(self, filepath: str) -> Dict[str, Any]:
        """
        Load a dataset file.
        
        Args:
            filepath: Path to CSV/Excel file
            
        Returns:
            Dict with dataset_id and metadata
            
        Raises:
            DataFormulatorAPIError: If API call fails
        """
        self._logger.info("Loading dataset", filepath=filepath)
        
        try:
            # Upload file
            with open(filepath, "rb") as f:
                files = {"file": f}
                response = await self.client.post(
                    "/api/data/load",
                    files=files
                )
            
            response.raise_for_status()
            result = response.json()
            
            self._logger.info(
                "Dataset loaded",
                dataset_id=result["dataset_id"],
                rows=result["metadata"]["rows"]
            )
            
            return result
            
        except httpx.HTTPError as e:
            self._logger.error("Failed to load data", error=str(e))
            raise DataFormulatorAPIError(f"Failed to load data: {e}")
    
    async def get_schema(self, dataset_id: str) -> List[Dict[str, Any]]:
        """
        Get dataset schema.
        
        Args:
            dataset_id: Dataset identifier
            
        Returns:
            List of column definitions
        """
        try:
            response = await self.client.get(f"/api/data/{dataset_id}/schema")
            response.raise_for_status()
            return response.json()["columns"]
        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(f"Failed to get schema: {e}")
    
    async def get_sample(self, dataset_id: str, n: int = 100) -> List[Dict[str, Any]]:
        """Get sample rows from dataset."""
        try:
            response = await self.client.get(
                f"/api/data/{dataset_id}/sample",
                params={"n": n}
            )
            response.raise_for_status()
            return response.json()["rows"]
        except httpx.HTTPError as e:
            raise DataFormulatorAPIError(f"Failed to get sample: {e}")
    
    async def transform(
        self,
        dataset_id: str,
        instruction: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a data transformation.
        
        Args:
            dataset_id: Dataset to transform
            instruction: Natural language transformation instruction
            context: Conversation context (schema, history, etc.)
            
        Returns:
            Dict with transformation result
            
        Raises:
            TransformationError: If transformation fails
        """
        self._logger.info(
            "Executing transformation",
            dataset_id=dataset_id,
            instruction=instruction[:50]
        )
        
        try:
            payload = {
                "dataset_id": dataset_id,
                "instruction": instruction,
                "context": context,
                "model": "claude-cli/claude-sonnet-4-20250514"  # Use our custom provider
            }
            
            response = await self._retry_request(
                lambda: self.client.post("/api/transform", json=payload)
            )
            
            response.raise_for_status()
            result = response.json()
            
            self._logger.info(
                "Transformation complete",
                transformation_id=result.get("transformation_id"),
                execution_time=result.get("execution_time_ms")
            )
            
            return result
            
        except httpx.HTTPError as e:
            self._logger.error("Transformation failed", error=str(e))
            raise TransformationError(f"Transformation failed: {e}")
    
    async def visualize(
        self,
        dataset_id: str,
        instruction: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a visualization.
        
        Args:
            dataset_id: Dataset to visualize
            instruction: Natural language visualization instruction
            context: Conversation context
            
        Returns:
            Dict with visualization result
        """
        self._logger.info(
            "Generating visualization",
            dataset_id=dataset_id,
            instruction=instruction[:50]
        )
        
        try:
            payload = {
                "dataset_id": dataset_id,
                "instruction": instruction,
                "context": context,
                "model": "claude-cli/claude-sonnet-4-20250514"
            }
            
            response = await self._retry_request(
                lambda: self.client.post("/api/visualize", json=payload)
            )
            
            response.raise_for_status()
            result = response.json()
            
            self._logger.info(
                "Visualization generated",
                visualization_id=result.get("visualization_id")
            )
            
            return result
            
        except httpx.HTTPError as e:
            self._logger.error("Visualization failed", error=str(e))
            raise DataFormulatorAPIError(f"Visualization failed: {e}")
    
    async def _retry_request(self, request_func, max_retries: Optional[int] = None):
        """
        Retry a request with exponential backoff.
        
        Args:
            request_func: Async function that returns response
            max_retries: Maximum retry attempts (uses config default if None)
            
        Returns:
            Response object
        """
        max_retries = max_retries or self.config.retry_attempts
        
        for attempt in range(max_retries):
            try:
                return await request_func()
            except httpx.HTTPError as e:
                if attempt == max_retries - 1:
                    raise
                
                # Exponential backoff
                wait_time = 2 ** attempt
                self._logger.warning(
                    "Request failed, retrying",
                    attempt=attempt + 1,
                    wait_time=wait_time,
                    error=str(e)
                )
                await asyncio.sleep(wait_time)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
```

---

## 9. PHASE 6: INTEGRATION & TESTING

### 9.1 Main Entry Point

**File: `src/main.py`**

```python
"""
Main entry point for Claude Data Formulator Proxy.
"""
import asyncio
import sys
from pathlib import Path
import structlog

from .utils.config import get_config
from .utils.logging import setup_logging, get_logger
from .utils.errors import ProxyError
from .provider.litellm_provider import initialize_provider, register_provider
from .client.data_formulator import DataFormulatorClient
from .conversation.manager import ConversationManager


logger = get_logger(__name__)


async def main():
    """Main async entry point."""
    try:
        # Load configuration
        config = get_config()
        
        # Setup logging
        setup_logging(
            level=config.logging.level,
            log_file=config.logging.file,
            format_type=config.logging.format
        )
        
        logger.info(
            "Starting Claude Data Formulator Proxy",
            environment=config.environment,
            debug=config.debug
        )
        
        # Initialize CLI provider
        logger.info("Initializing Claude Code CLI provider...")
        cli_provider = initialize_provider(config.cli_pool)
        register_provider()
        logger.info("CLI provider initialized")
        
        # Initialize Data Formulator client
        logger.info("Initializing Data Formulator client...")
        df_client = DataFormulatorClient(config.data_formulator)
        
        # Health check
        if not await df_client.health_check():
            logger.error("Data Formulator backend not healthy!")
            print("ERROR: Data Formulator backend is not responding.")
            print("Please start Data Formulator first:")
            print("  cd path/to/data-formulator")
            print("  python -m data_formulator.app")
            return 1
        
        logger.info("Data Formulator client initialized")
        
        # Create conversation manager
        conversation = ConversationManager(df_client)
        
        # Interactive loop
        print("\n" + "="*60)
        print("Claude Data Formulator Proxy")
        print("="*60)
        print("\nType your data analysis requests in natural language.")
        print("Type 'exit' or 'quit' to end the session.\n")
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "bye"]:
                    print("\nGoodbye!")
                    break
                
                # Process message
                print("Claude: ", end="", flush=True)
                response = await conversation.process_message(user_input)
                print(response)
                print()
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                logger.error("Error in conversation loop", error=str(e))
                print(f"\nError: {e}\n")
        
        # Cleanup
        logger.info("Shutting down...")
        await df_client.close()
        
        return 0
        
    except ProxyError as e:
        logger.error("Proxy error", error=str(e))
        print(f"ERROR: {e}")
        return 1
    except Exception as e:
        logger.exception("Unexpected error")
        print(f"FATAL ERROR: {e}")
        return 1


def run():
    """Synchronous entry point."""
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nInterrupted")
        sys.exit(130)


if __name__ == "__main__":
    run()
```

### 9.2 Integration Tests

**File: `tests/integration/test_end_to_end.py`**

```python
"""
End-to-end integration tests.
"""
import pytest
import asyncio
from pathlib import Path

from src.main import ConversationManager
from src.client.data_formulator import DataFormulatorClient
from src.utils.config import get_config, DataFormulatorConfig


@pytest.fixture
async def df_client():
    """Create Data Formulator client."""
    config = DataFormulatorConfig()
    client = DataFormulatorClient(config)
    
    # Check if Data Formulator is running
    healthy = await client.health_check()
    if not healthy:
        pytest.skip("Data Formulator backend not running")
    
    yield client
    await client.close()


@pytest.fixture
async def conversation(df_client):
    """Create conversation manager."""
    return ConversationManager(df_client)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_load_and_explore(conversation):
    """Test loading data and exploring it."""
    # Create test CSV
    test_file = Path("test_data.csv")
    test_file.write_text("region,sales\nWest,1000\nEast,2000\n")
    
    try:
        # Load data
        response1 = await conversation.process_message(f"Load {test_file}")
        assert "Loaded dataset" in response1
        assert "2 rows" in response1
        
        # Explore columns
        response2 = await conversation.process_message("What columns are in the dataset?")
        assert "region" in response2
        assert "sales" in response2
        
    finally:
        test_file.unlink()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_visualize_flow(conversation):
    """Test complete visualization workflow."""
    # Create test data
    test_file = Path("sales_test.csv")
    test_file.write_text("""region,sales,month
West,1000,Jan
East,2000,Jan
West,1500,Feb
East,2500,Feb
""")
    
    try:
        # Load
        await conversation.process_message(f"Load {test_file}")
        
        # Visualize
        response = await conversation.process_message("Show me sales by region")
        
        assert "visualization" in response.lower() or "chart" in response.lower()
        # Should mention the data
        assert "West" in response or "East" in response
        
    finally:
        test_file.unlink()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_transform_flow(conversation):
    """Test data transformation workflow."""
    # Create test data
    test_file = Path("transform_test.csv")
    test_file.write_text("""product,quantity,price
A,10,5
B,20,3
A,15,5
""")
    
    try:
        # Load
        await conversation.process_message(f"Load {test_file}")
        
        # Transform - calculate total
        response = await conversation.process_message(
            "Calculate total revenue (quantity * price)"
        )
        
        assert "transformation" in response.lower() or "code" in response.lower()
        assert "```python" in response  # Should show code
        
    finally:
        test_file.unlink()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_multi_turn_conversation(conversation):
    """Test multi-turn conversation with context."""
    test_file = Path("context_test.csv")
    test_file.write_text("""year,revenue
2022,1000
2023,1500
2024,2000
""")
    
    try:
        # Turn 1: Load
        r1 = await conversation.process_message(f"Load {test_file}")
        assert "Loaded" in r1
        
        # Turn 2: First analysis
        r2 = await conversation.process_message("Show me revenue by year")
        assert r2
        
        # Turn 3: Follow-up (uses context)
        r3 = await conversation.process_message("Now filter to just 2024")
        assert "2024" in r3
        
        # Turn 4: Another follow-up
        r4 = await conversation.process_message("What's the total?")
        assert r4
        
        # Check conversation history
        assert len(conversation.context.messages) >= 8  # 4 turns × 2 messages
        
    finally:
        test_file.unlink()
```

**Run integration tests:**
```bash
# Make sure Data Formulator is running first
pytest tests/integration/ -v -m integration
```

---

## 10. PHASE 7: DEPLOYMENT SETUP

### 10.1 Startup Script

**File: `scripts/start.sh`**

```bash
#!/bin/bash
# Startup script for Claude Data Formulator Proxy

set -e

echo "Starting Claude Data Formulator Proxy..."

# Check prerequisites
if ! command -v claude &> /dev/null; then
    echo "ERROR: claude CLI not found. Please install:"
    echo "  npm install -g @anthropic-ai/claude-code"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "ERROR: python3 not found"
    exit 1
fi

# Check Claude authentication
echo "Checking Claude authentication..."
if ! claude --version &> /dev/null; then
    echo "ERROR: Claude CLI not properly installed"
    exit 1
fi

# Check if Data Formulator is running
echo "Checking Data Formulator backend..."
if ! curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo "WARNING: Data Formulator backend not responding"
    echo "Starting Data Formulator..."
    
    # Try to start Data Formulator in background
    if [ -d "../data-formulator" ]; then
        cd ../data-formulator
        source venv/bin/activate
        python -m data_formulator.app &
        DF_PID=$!
        cd -
        
        # Wait for it to start
        echo "Waiting for Data Formulator to start..."
        for i in {1..30}; do
            if curl -s http://localhost:5000/health > /dev/null 2>&1; then
                echo "Data Formulator started"
                break
            fi
            sleep 1
        done
    else
        echo "ERROR: Data Formulator not found at ../data-formulator"
        echo "Please start it manually:"
        echo "  cd path/to/data-formulator"
        echo "  python -m data_formulator.app"
        exit 1
    fi
fi

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Create logs directory
mkdir -p logs

# Start the proxy
echo "Starting proxy..."
python -m src.main

# Cleanup on exit
trap "echo 'Shutting down...'; kill $DF_PID 2>/dev/null || true" EXIT
```

**Make executable:**
```bash
chmod +x scripts/start.sh
```

### 10.2 Docker Setup (Optional)

**File: `Dockerfile`**

```dockerfile
FROM python:3.11-slim

# Install Node.js for Claude CLI
RUN apt-get update && \
    apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Install Claude CLI
RUN npm install -g @anthropic-ai/claude-code

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY src/ ./src/
COPY config/ ./config/

# Create logs directory
RUN mkdir -p logs

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run application
CMD ["python", "-m", "src.main"]
```

**File: `docker-compose.yml`**

```yaml
version: '3.8'

services:
  data-formulator:
    build: ../data-formulator
    ports:
      - "5000:5000"
    environment:
      - ANTHROPIC_ENABLED=true
      - ANTHROPIC_API_KEY=placeholder
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 10s
      timeout: 5s
      retries: 5

  proxy:
    build: .
    depends_on:
      data-formulator:
        condition: service_healthy
    environment:
      - DATA_FORMULATOR__BASE_URL=http://data-formulator:5000
      - CLI_POOL__POOL_SIZE=4
    volumes:
      - ./config:/app/config
      - ./logs:/app/logs
    stdin_open: true
    tty: true
```

---

## 11. CONFIGURATION MANAGEMENT

### 11.1 Environment Variables

**File: `.env.example`**

```env
# Environment
ENVIRONMENT=development
DEBUG=true

# CLI Pool Configuration
CLI_POOL__POOL_SIZE=4
CLI_POOL__TIMEOUT=30
CLI_POOL__MODEL=claude-sonnet-4-20250514
CLI_POOL__MAX_TOKENS=4096
CLI_POOL__HEALTH_CHECK_INTERVAL=60
CLI_POOL__MAX_RETRIES=2

# Data Formulator Configuration
DATA_FORMULATOR__BASE_URL=http://localhost:5000
DATA_FORMULATOR__TIMEOUT=30
DATA_FORMULATOR__MAX_CONNECTIONS=5
DATA_FORMULATOR__RETRY_ATTEMPTS=3

# Fallback Configuration
FALLBACK__ENABLED=true
FALLBACK__API_KEY=  # Optional: Anthropic API key for fallback
FALLBACK__FAILURE_THRESHOLD=5
FALLBACK__RESET_TIMEOUT=60

# Logging Configuration
LOGGING__LEVEL=INFO
LOGGING__FORMAT=json
LOGGING__FILE=logs/app.log
LOGGING__MAX_SIZE_MB=100

# Monitoring Configuration
MONITORING__ENABLED=true
MONITORING__PORT=9090
MONITORING__PATH=/metrics

# Session Management
SESSION_TIMEOUT_MINUTES=30
MAX_DATASET_ROWS=100000
```

**Setup:**
```bash
cp .env.example .env
# Edit .env with your settings
```

### 11.2 Production Configuration

**File: `config/config.production.yaml`**

```yaml
environment: production
debug: false

cli_pool:
  pool_size: 8  # More workers for production
  timeout: 45
  model: claude-sonnet-4-20250514
  max_tokens: 4096
  health_check_interval: 30  # More frequent checks
  max_retries: 3

data_formulator:
  base_url: http://data-formulator:5000
  timeout: 45
  max_connections: 10
  retry_attempts: 3

fallback:
  enabled: true
  api_key: ${ANTHROPIC_API_KEY}  # From env var
  failure_threshold: 3
  reset_timeout: 30

logging:
  level: INFO
  format: json
  file: /var/log/claude-proxy/app.log
  max_size_mb: 500

monitoring:
  enabled: true
  port: 9090
  path: /metrics

session_timeout_minutes: 15  # Shorter for production
max_dataset_rows: 500000  # Allow larger datasets
```

---

## 12. TESTING GUIDE

### 12.1 Run All Tests

```bash
# Unit tests only
pytest tests/ -v --ignore=tests/integration

# Integration tests (requires Data Formulator running)
pytest tests/integration/ -v -m integration

# All tests with coverage
pytest tests/ -v --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

### 12.2 Manual Testing Checklist

**Basic Functionality:**
```bash
# Start the proxy
./scripts/start.sh

# In the interactive prompt:
> Load test_data.csv
# Should load successfully

> What columns are in the dataset?
# Should list columns

> Show me sales by region
# Should generate visualization

> Filter to just Q4
# Should apply filter

> exit
```

**Error Handling:**
```bash
> Load nonexistent.csv
# Should show friendly error

> Show me visualization
# (without loading data first)
# Should prompt to load data

> Calculate impossible_column
# Should explain column doesn't exist
```

**Performance:**
```bash
# Load large dataset (10K+ rows)
> Load large_data.csv

# Should complete in reasonable time (<10s)

# Multiple concurrent requests
# (Open multiple terminal sessions)
# Should handle concurrently without errors
```

---

## 13. TROUBLESHOOTING

### 13.1 Common Issues

**Issue: "claude: command not found"**
```bash
# Install Claude CLI
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
```

**Issue: "Claude CLI not authenticated"**
```bash
# Authenticate
claude auth

# Follow prompts to sign in
```

**Issue: "Data Formulator backend not responding"**
```bash
# Check if running
curl http://localhost:5000/health

# If not running, start it
cd path/to/data-formulator
source venv/bin/activate
python -m data_formulator.app
```

**Issue: "CLI process pool initialization failed"**
```bash
# Check Claude CLI works
echo "Hello" | claude

# Check available memory
free -h  # Should have at least 4 GB available

# Reduce pool size in config
CLI_POOL__POOL_SIZE=2  # In .env
```

**Issue: "Module not found" errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Make sure virtual environment is activated
source venv/bin/activate
```

**Issue: High latency (>10s responses)**
```bash
# Check CLI worker status
# (Add debug logging)
DEBUG=true python -m src.main

# Look for:
# - Worker failures (high failure rate)
# - Queue depth (should be near 0)
# - Timeout errors
```

### 13.2 Debug Mode

Enable detailed logging:

```bash
# In .env
DEBUG=true
LOGGING__LEVEL=DEBUG

# Run
python -m src.main
```

Check logs:
```bash
tail -f logs/app.log | jq .  # If JSON format
```

### 13.3 Health Checks

**Check CLI Pool:**
```python
# In Python REPL
from src.cli_pool.manager import CLIPoolManager
from src.utils.config import get_config

config = get_config()
pool = CLIPoolManager(config.cli_pool)
await pool.initialize()

# Check stats
stats = pool.get_stats()
print(stats)
```

**Check Data Formulator:**
```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/status  # If available
```

---

## 14. OPERATIONAL PROCEDURES

### 14.1 Starting the System

```bash
# 1. Start Data Formulator (in separate terminal)
cd path/to/data-formulator
source venv/bin/activate
python -m data_formulator.app

# 2. Start Proxy (in another terminal)
cd path/to/claude-data-formulator-proxy
./scripts/start.sh

# 3. Verify both are running
curl http://localhost:5000/health  # Data Formulator
# Proxy should show interactive prompt
```

### 14.2 Stopping the System

```bash
# In proxy terminal: Ctrl+C or type "exit"

# Stop Data Formulator: Ctrl+C in its terminal

# Or use stop script:
./scripts/stop.sh
```

### 14.3 Monitoring

**Check logs:**
```bash
# Real-time
tail -f logs/app.log

# Search for errors
grep ERROR logs/app.log

# View structured logs
cat logs/app.log | jq 'select(.level=="ERROR")'
```

**Check metrics (if enabled):**
```bash
curl http://localhost:9090/metrics
```

### 14.4 Backup and Recovery

**Configuration backup:**
```bash
# Backup config
cp config/config.yaml config/config.yaml.backup
cp .env .env.backup

# Restore
cp config/config.yaml.backup config/config.yaml
cp .env.backup .env
```

**Session recovery:**
- Sessions are in-memory only (no persistence)
- Users must reload data after restart
- Future enhancement: Add optional persistence

---

## APPENDIX A: COMPLETE EXAMPLE SESSION

```bash
$ ./scripts/start.sh

Starting Claude Data Formulator Proxy...
Checking Claude authentication... ✓
Checking Data Formulator backend... ✓
CLI provider initialized
Data Formulator client initialized

============================================================
Claude Data Formulator Proxy
============================================================

Type your data analysis requests in natural language.
Type 'exit' or 'quit' to end the session.

You: Load sales_data.csv

Claude: Loaded dataset: sales_data.csv
- 5,234 rows
- 8 columns: date, region, product, quantity, price, revenue, cost, profit

What would you like to analyze?

You: Show me total revenue by region

Claude: Here's your visualization:

I've created a bar chart showing total revenue by region. The West region leads
with $2.3M (34% of total), followed by East at $1.9M (28%), South at $1.5M (22%),
and North at $1.1M (16%).

The West region generates 2.1x more revenue than the North region.

[Chart: http://localhost:5000/viz/abc123.html]

Would you like to explore this further or try a different visualization?

You: Now show me just Q4 2024

Claude: Filtering data to Q4 2024 (Oct-Dec)... Done.

Now showing 1,023 rows from Q4 2024.

The revenue distribution shifted in Q4:
- East: $580K (32%) - now leading!
- West: $520K (29%)
- South: $380K (21%)
- North: $320K (18%)

The East region overtook West in Q4. Would you like me to regenerate the 
visualization with this filtered data?

You: Yes, and make it a line chart showing the trend

Claude: Here's your updated visualization:

I've created a line chart showing revenue trends for Q4 2024. 

Key insights:
- All regions show growth through Q4
- East had the strongest growth (+15% from Oct to Dec)
- West remained relatively stable
- North recovered after a November dip

[Chart: http://localhost:5000/viz/def456.html]

Would you like to explore any specific region in more detail?

You: What drove the East region's growth?

Claude: Let me break down East region performance by product...

[Analysis continues...]

You: exit

Goodbye!
Shutting down...
```

---

## APPENDIX B: QUICK REFERENCE

### Commands

```bash
# Start system
./scripts/start.sh

# Stop system
Ctrl+C or type "exit"

# Run tests
pytest tests/ -v

# Check health
curl http://localhost:5000/health  # Data Formulator
# Proxy: look for "initialized" in startup logs

# View logs
tail -f logs/app.log

# Debug mode
DEBUG=true python -m src.main
```

### File Locations

```
config/config.yaml        - Main configuration
.env                      - Environment variables
logs/app.log              - Application logs
src/main.py               - Entry point
tests/                    - Test files
```

### Port Usage

```
5000  - Data Formulator backend
8080  - Reserved (not used in this implementation)
9090  - Metrics endpoint (if enabled)
```

---

## DOCUMENT STATUS

**Status:** Implementation Ready  
**Last Updated:** November 2025  
**Version:** 1.0  

**Next Steps:**
1. Set up development environment
2. Implement Phase 1-2 (infrastructure + CLI pool)
3. Test CLI pool thoroughly
4. Implement Phase 3-4 (provider + conversation)
5. Integration testing
6. Production deployment

**Estimated Timeline:** 10 weeks (2 developers)

---

**End of Implementation Guide**
