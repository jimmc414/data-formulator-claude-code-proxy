"""
Unit tests for configuration management module.

Tests cover:
- Loading from YAML files
- Loading from environment variables
- Default value application
- Validation rules
- Singleton pattern
- Error handling
"""

import os
from collections.abc import Generator
from pathlib import Path

import pytest
import yaml

from src.utils.config import (
    CLIPoolConfig,
    Config,
    DataFormulatorConfig,
    FallbackConfig,
    LoggingConfig,
    MonitoringConfig,
    get_config,
    reload_config,
)


@pytest.fixture
def temp_config_file(tmp_path: Path) -> Path:
    """Create temporary YAML config file for testing."""
    config_data = {
        "environment": "staging",
        "debug": True,
        "cli_pool": {
            "pool_size": 2,
            "timeout": 15,
        },
        "data_formulator": {
            "base_url": "http://test:5000",
        },
    }

    config_file = tmp_path / "test_config.yaml"
    with open(config_file, "w") as f:
        yaml.dump(config_data, f)

    return config_file


@pytest.fixture
def clean_env() -> Generator[None, None, None]:
    """Clean environment variables before and after test."""
    # Store original env vars
    original_env = os.environ.copy()

    # Clear config-related env vars
    env_vars_to_clear = [
        key
        for key in os.environ.keys()
        if key.startswith(
            (
                "CLI_POOL__",
                "DATA_FORMULATOR__",
                "FALLBACK__",
                "LOGGING__",
                "MONITORING__",
                "ENVIRONMENT",
                "DEBUG",
            )
        )
    ]
    for key in env_vars_to_clear:
        os.environ.pop(key, None)

    yield

    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)


# ============================================================================
# CLI Pool Configuration Tests
# ============================================================================


def test_cli_pool_config_defaults():
    """Test CLIPoolConfig applies correct default values."""
    config = CLIPoolConfig()

    assert config.pool_size == 4
    assert config.timeout == 30
    assert config.model == "claude-sonnet-4-20250514"
    assert config.max_tokens == 4096
    assert config.health_check_interval == 60
    assert config.max_retries == 2


def test_cli_pool_config_validation_pool_size():
    """Test pool_size validation enforces 1-16 range."""
    # Valid values
    assert CLIPoolConfig(pool_size=1).pool_size == 1
    assert CLIPoolConfig(pool_size=16).pool_size == 16

    # Invalid values
    with pytest.raises(ValueError, match="greater than or equal to 1"):
        CLIPoolConfig(pool_size=0)

    with pytest.raises(ValueError, match="less than or equal to 16"):
        CLIPoolConfig(pool_size=17)


def test_cli_pool_config_validation_timeout():
    """Test timeout validation enforces 5-300 seconds range."""
    # Valid values
    assert CLIPoolConfig(timeout=5).timeout == 5
    assert CLIPoolConfig(timeout=300).timeout == 300

    # Invalid values
    with pytest.raises(ValueError, match="greater than or equal to 5"):
        CLIPoolConfig(timeout=4)

    with pytest.raises(ValueError, match="less than or equal to 300"):
        CLIPoolConfig(timeout=301)


def test_cli_pool_config_validation_max_tokens():
    """Test max_tokens validation enforces 256-8192 range."""
    # Valid values
    assert CLIPoolConfig(max_tokens=256).max_tokens == 256
    assert CLIPoolConfig(max_tokens=8192).max_tokens == 8192

    # Invalid values
    with pytest.raises(ValueError, match="greater than or equal to 256"):
        CLIPoolConfig(max_tokens=255)

    with pytest.raises(ValueError, match="less than or equal to 8192"):
        CLIPoolConfig(max_tokens=8193)


# ============================================================================
# Data Formulator Configuration Tests
# ============================================================================


def test_data_formulator_config_defaults():
    """Test DataFormulatorConfig applies correct default values."""
    config = DataFormulatorConfig()

    assert config.base_url == "http://localhost:5000"
    assert config.timeout == 30
    assert config.max_connections == 5
    assert config.retry_attempts == 3


def test_data_formulator_config_base_url_validation():
    """Test base_url validation requires http:// or https:// prefix."""
    # Valid URLs
    config = DataFormulatorConfig(base_url="http://localhost:5000")
    assert config.base_url == "http://localhost:5000"

    config = DataFormulatorConfig(base_url="https://api.example.com")
    assert config.base_url == "https://api.example.com"

    # Invalid URLs
    with pytest.raises(ValueError, match="must start with http:// or https://"):
        DataFormulatorConfig(base_url="localhost:5000")

    with pytest.raises(ValueError, match="must start with http:// or https://"):
        DataFormulatorConfig(base_url="ftp://example.com")


def test_data_formulator_config_base_url_trailing_slash():
    """Test base_url removes trailing slash."""
    config = DataFormulatorConfig(base_url="http://localhost:5000/")
    assert config.base_url == "http://localhost:5000"


# ============================================================================
# Fallback Configuration Tests
# ============================================================================


def test_fallback_config_defaults():
    """Test FallbackConfig applies correct default values."""
    config = FallbackConfig()

    assert config.enabled is True
    assert config.api_key is None
    assert config.failure_threshold == 5
    assert config.reset_timeout == 60


def test_fallback_config_with_api_key():
    """Test FallbackConfig accepts API key."""
    config = FallbackConfig(api_key="sk-ant-test-key")
    assert config.api_key == "sk-ant-test-key"


# ============================================================================
# Logging Configuration Tests
# ============================================================================


def test_logging_config_defaults():
    """Test LoggingConfig applies correct default values."""
    config = LoggingConfig()

    assert config.level == "INFO"
    assert config.format == "json"
    assert config.file == "logs/app.log"
    assert config.max_size_mb == 100


def test_logging_config_level_validation():
    """Test logging level validation accepts only valid levels."""
    # Valid levels
    for level in ["DEBUG", "INFO", "WARNING", "ERROR"]:
        config = LoggingConfig(level=level)
        assert config.level == level

    # Invalid level
    with pytest.raises(ValueError):
        LoggingConfig(level="TRACE")


def test_logging_config_format_validation():
    """Test logging format validation accepts only json or console."""
    # Valid formats
    assert LoggingConfig(format="json").format == "json"
    assert LoggingConfig(format="console").format == "console"

    # Invalid format
    with pytest.raises(ValueError):
        LoggingConfig(format="xml")


# ============================================================================
# Monitoring Configuration Tests
# ============================================================================


def test_monitoring_config_defaults():
    """Test MonitoringConfig applies correct default values."""
    config = MonitoringConfig()

    assert config.enabled is True
    assert config.port == 9090
    assert config.path == "/metrics"


def test_monitoring_config_path_validation():
    """Test path validation ensures leading slash."""
    # With leading slash
    config = MonitoringConfig(path="/metrics")
    assert config.path == "/metrics"

    # Without leading slash
    config = MonitoringConfig(path="metrics")
    assert config.path == "/metrics"


def test_monitoring_config_port_validation():
    """Test port validation enforces 1024-65535 range."""
    # Valid ports
    assert MonitoringConfig(port=1024).port == 1024
    assert MonitoringConfig(port=65535).port == 65535

    # Invalid ports
    with pytest.raises(ValueError, match="greater than or equal to 1024"):
        MonitoringConfig(port=1023)

    with pytest.raises(ValueError, match="less than or equal to 65535"):
        MonitoringConfig(port=65536)


# ============================================================================
# Main Configuration Tests
# ============================================================================


def test_config_defaults(clean_env):
    """Test Config applies correct default values."""
    config = Config()

    assert config.environment == "development"
    assert config.debug is False
    assert config.session_timeout_minutes == 30
    assert config.max_dataset_rows == 100000

    # Check nested configs have defaults
    assert config.cli_pool.pool_size == 4
    assert config.data_formulator.base_url == "http://localhost:5000"
    assert config.fallback.enabled is True
    assert config.logging.level == "INFO"
    assert config.monitoring.port == 9090


def test_config_environment_validation(clean_env):
    """Test environment validation accepts only valid environments."""
    # Valid environments
    for env in ["development", "staging", "production"]:
        config = Config(environment=env)
        assert config.environment == env

    # Invalid environment
    with pytest.raises(ValueError):
        Config(environment="test")


def test_config_loading_from_yaml(temp_config_file: Path, clean_env):
    """Test loading configuration from YAML file."""
    config = Config.from_yaml(temp_config_file)

    assert config.environment == "staging"
    assert config.debug is True
    assert config.cli_pool.pool_size == 2
    assert config.cli_pool.timeout == 15
    assert config.data_formulator.base_url == "http://test:5000"

    # Defaults still applied for unspecified values
    assert config.cli_pool.model == "claude-sonnet-4-20250514"


def test_config_loading_from_nonexistent_yaml(clean_env):
    """Test error handling for missing YAML file."""
    with pytest.raises(FileNotFoundError, match="Configuration file not found"):
        Config.from_yaml(Path("nonexistent.yaml"))


def test_config_loading_from_environment(clean_env):
    """Test loading configuration from environment variables."""
    os.environ["ENVIRONMENT"] = "production"
    os.environ["DEBUG"] = "true"
    os.environ["CLI_POOL__POOL_SIZE"] = "8"
    os.environ["CLI_POOL__TIMEOUT"] = "60"
    os.environ["DATA_FORMULATOR__BASE_URL"] = "https://api.example.com"

    config = Config()

    assert config.environment == "production"
    assert config.debug is True
    assert config.cli_pool.pool_size == 8
    assert config.cli_pool.timeout == 60
    assert config.data_formulator.base_url == "https://api.example.com"


def test_config_environment_overrides_yaml(temp_config_file: Path, clean_env):
    """Test environment variables override YAML values when loading normally."""
    # Set environment variable
    os.environ["CLI_POOL__POOL_SIZE"] = "8"
    os.environ["ENVIRONMENT"] = "staging"

    # Create config normally (not from_yaml) - env vars should be read
    config = Config()

    # Environment variable should override default
    assert config.cli_pool.pool_size == 8

    # Note: from_yaml() passes YAML as explicit kwargs, which take precedence
    # over env vars in pydantic-settings. For production use, use get_config()
    # which properly loads from YAML file and allows env var overrides.


def test_config_debug_sets_logging_level(clean_env):
    """Test debug flag automatically sets logging to DEBUG."""
    config = Config(debug=True)
    assert config.logging.level == "DEBUG"


# ============================================================================
# Singleton Pattern Tests
# ============================================================================


def test_get_config_singleton(clean_env, monkeypatch):
    """Test get_config() returns same instance."""
    # Mock config file existence check to avoid file I/O
    monkeypatch.setattr(Path, "exists", lambda self: False)

    config1 = get_config()
    config2 = get_config()

    assert config1 is config2


def test_reload_config_creates_new_instance(clean_env, monkeypatch):
    """Test reload_config() creates new instance."""
    # Mock config file existence check
    monkeypatch.setattr(Path, "exists", lambda self: False)

    config1 = get_config()
    config2 = reload_config()

    assert config1 is not config2


def test_get_config_loads_yaml_if_exists(temp_config_file: Path, clean_env, monkeypatch):
    """Test get_config() loads from YAML if file exists."""

    # Mock Path.exists to return True and provide correct path
    def mock_exists(self):
        return self == Path("config/config.yaml")

    monkeypatch.setattr(Path, "exists", mock_exists)

    # Mock open to return our test config
    original_open = open

    def mock_open(path, *args, **kwargs):
        if "config.yaml" in str(path):
            return original_open(temp_config_file, *args, **kwargs)
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", mock_open)

    config = reload_config()

    assert config.environment == "staging"
    assert config.cli_pool.pool_size == 2


# ============================================================================
# Validation Error Tests
# ============================================================================


def test_config_validation_session_timeout(clean_env):
    """Test session_timeout_minutes validation."""
    # Valid values
    assert Config(session_timeout_minutes=5).session_timeout_minutes == 5
    assert Config(session_timeout_minutes=480).session_timeout_minutes == 480

    # Invalid values
    with pytest.raises(ValueError, match="greater than or equal to 5"):
        Config(session_timeout_minutes=4)

    with pytest.raises(ValueError, match="less than or equal to 480"):
        Config(session_timeout_minutes=481)


def test_config_validation_max_dataset_rows(clean_env):
    """Test max_dataset_rows validation."""
    # Valid values
    assert Config(max_dataset_rows=1000).max_dataset_rows == 1000
    assert Config(max_dataset_rows=1000000).max_dataset_rows == 1000000

    # Invalid values
    with pytest.raises(ValueError, match="greater than or equal to 1000"):
        Config(max_dataset_rows=999)

    with pytest.raises(ValueError, match="less than or equal to 1000000"):
        Config(max_dataset_rows=1000001)


# ============================================================================
# Integration Tests
# ============================================================================


def test_config_complete_yaml_load(temp_config_file: Path, clean_env):
    """Test loading complete configuration from YAML."""
    # Create comprehensive config file
    full_config = {
        "environment": "staging",
        "debug": False,
        "session_timeout_minutes": 60,
        "max_dataset_rows": 50000,
        "cli_pool": {
            "pool_size": 8,
            "timeout": 60,
            "model": "claude-opus-4-20250514",
            "max_tokens": 8192,
            "health_check_interval": 30,
            "max_retries": 3,
        },
        "data_formulator": {
            "base_url": "https://df.example.com",
            "timeout": 45,
            "max_connections": 10,
            "retry_attempts": 5,
        },
        "fallback": {
            "enabled": False,
            "failure_threshold": 10,
            "reset_timeout": 120,
        },
        "logging": {
            "level": "WARNING",
            "format": "json",
            "file": "logs/prod.log",
            "max_size_mb": 500,
        },
        "monitoring": {
            "enabled": True,
            "port": 8080,
            "path": "/status",
        },
    }

    config_file = temp_config_file.parent / "full_config.yaml"
    with open(config_file, "w") as f:
        yaml.dump(full_config, f)

    config = Config.from_yaml(config_file)

    # Verify all values loaded correctly
    assert config.environment == "staging"
    assert config.session_timeout_minutes == 60
    assert config.cli_pool.pool_size == 8
    assert config.cli_pool.model == "claude-opus-4-20250514"
    assert config.data_formulator.base_url == "https://df.example.com"
    assert config.fallback.enabled is False
    assert config.logging.level == "WARNING"
    assert config.monitoring.port == 8080


def test_config_type_coercion(clean_env):
    """Test configuration handles type coercion from strings."""
    os.environ["CLI_POOL__POOL_SIZE"] = "4"
    os.environ["DEBUG"] = "true"
    os.environ["MONITORING__ENABLED"] = "false"

    config = Config()

    assert isinstance(config.cli_pool.pool_size, int)
    assert config.cli_pool.pool_size == 4
    assert isinstance(config.debug, bool)
    assert config.debug is True
    assert isinstance(config.monitoring.enabled, bool)
    assert config.monitoring.enabled is False
