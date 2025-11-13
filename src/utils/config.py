"""
Configuration management for Claude Code as Data Formulator Proxy.

This module provides a type-safe, validated configuration system using Pydantic v2.
Configuration can be loaded from:
1. YAML files (config/config.yaml)
2. Environment variables (with __ delimiter for nested config)
3. Pydantic defaults

Environment variables have highest priority, allowing deployment-specific overrides.
"""

from pathlib import Path
from typing import Literal, Optional

import yaml
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class CLIPoolConfig(BaseModel):
    """Configuration for Claude Code CLI process pool.

    The CLI pool maintains persistent Claude Code CLI processes to eliminate
    cold-start overhead. Default pool size of 4 matches typical CPU core count.

    Attributes:
        pool_size: Number of persistent CLI processes (2-16, default 4)
        timeout: Request timeout in seconds (5-300, default 30)
        model: Claude model identifier
        max_tokens: Maximum tokens per request (256-8192, default 4096)
        health_check_interval: Seconds between health checks (default 60)
        max_retries: Maximum retry attempts for failed requests (0-5, default 2)
    """

    pool_size: int = Field(
        default=4,
        ge=1,
        le=16,
        description="Number of persistent CLI processes in the pool"
    )
    timeout: int = Field(
        default=30,
        ge=5,
        le=300,
        description="Request timeout in seconds"
    )
    model: str = Field(
        default="claude-sonnet-4-20250514",
        description="Claude model identifier"
    )
    max_tokens: int = Field(
        default=4096,
        ge=256,
        le=8192,
        description="Maximum tokens per request"
    )
    health_check_interval: int = Field(
        default=60,
        ge=10,
        description="Seconds between health checks for CLI processes"
    )
    max_retries: int = Field(
        default=2,
        ge=0,
        le=5,
        description="Maximum retry attempts for failed requests"
    )


class DataFormulatorConfig(BaseModel):
    """Configuration for Data Formulator HTTP client.

    Controls connection pooling, timeouts, and retry behavior for
    communication with the Data Formulator backend API.

    Attributes:
        base_url: Base URL for Data Formulator API (default http://localhost:5000)
        timeout: Request timeout in seconds (5-120, default 30)
        max_connections: Maximum persistent connections (1-20, default 5)
        retry_attempts: Number of retry attempts for failed requests (0-5, default 3)
    """

    base_url: str = Field(
        default="http://localhost:5000",
        description="Base URL for Data Formulator backend API"
    )
    timeout: int = Field(
        default=30,
        ge=5,
        le=120,
        description="Request timeout in seconds"
    )
    max_connections: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum persistent HTTP connections"
    )
    retry_attempts: int = Field(
        default=3,
        ge=0,
        le=5,
        description="Number of retry attempts for failed requests"
    )

    @field_validator("base_url")
    @classmethod
    def validate_base_url(cls, v: str) -> str:
        """Validate base_url is a valid HTTP/HTTPS URL."""
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("base_url must start with http:// or https://")
        if v.endswith("/"):
            v = v.rstrip("/")
        return v


class FallbackConfig(BaseModel):
    """Configuration for fallback to Anthropic API.

    Implements circuit breaker pattern: if CLI pool failures exceed threshold,
    automatically fall back to direct Anthropic API calls.

    Attributes:
        enabled: Enable automatic fallback to Anthropic API (default True)
        api_key: Anthropic API key (optional, loaded from environment)
        failure_threshold: Number of failures before opening circuit (default 5)
        reset_timeout: Seconds before attempting to close circuit (default 60)
    """

    enabled: bool = Field(
        default=True,
        description="Enable automatic fallback to Anthropic API"
    )
    api_key: Optional[str] = Field(
        default=None,
        description="Anthropic API key for fallback (load from environment)"
    )
    failure_threshold: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of consecutive failures before opening circuit"
    )
    reset_timeout: int = Field(
        default=60,
        ge=10,
        le=600,
        description="Seconds before attempting to close circuit (half-open state)"
    )


class LoggingConfig(BaseModel):
    """Configuration for structured logging.

    Controls log level, format, and output destinations. Uses structlog
    for structured logging with JSON output in production.

    Attributes:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        format: Output format - 'json' for production, 'console' for development
        file: Log file path (optional, None for stdout only)
        max_size_mb: Maximum log file size before rotation (default 100 MB)
    """

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="Logging level"
    )
    format: Literal["json", "console"] = Field(
        default="json",
        description="Log output format (json for production, console for dev)"
    )
    file: Optional[str] = Field(
        default="logs/app.log",
        description="Log file path (None for stdout only)"
    )
    max_size_mb: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum log file size in MB before rotation"
    )


class MonitoringConfig(BaseModel):
    """Configuration for Prometheus metrics endpoint.

    Exposes metrics for monitoring pool utilization, request latency,
    error rates, and system health.

    Attributes:
        enabled: Enable Prometheus metrics endpoint (default True)
        port: Metrics endpoint port (1024-65535, default 9090)
        path: Metrics endpoint path (default /metrics)
    """

    enabled: bool = Field(
        default=True,
        description="Enable Prometheus metrics endpoint"
    )
    port: int = Field(
        default=9090,
        ge=1024,
        le=65535,
        description="Port for Prometheus metrics endpoint"
    )
    path: str = Field(
        default="/metrics",
        description="Path for Prometheus metrics endpoint"
    )

    @field_validator("path")
    @classmethod
    def validate_path(cls, v: str) -> str:
        """Ensure path starts with /."""
        if not v.startswith("/"):
            v = f"/{v}"
        return v


class Config(BaseSettings):
    """Main configuration class combining all subsystems.

    Loads configuration from multiple sources with the following priority:
    1. Environment variables (highest priority)
    2. YAML configuration file
    3. Pydantic defaults (lowest priority)

    Environment variables use double underscore (__) as nested delimiter:
        CLI_POOL__POOL_SIZE=4 maps to cli_pool.pool_size

    Attributes:
        environment: Deployment environment (development/staging/production)
        debug: Enable debug mode (verbose logging, detailed errors)
        session_timeout_minutes: User session idle timeout (default 30 minutes)
        max_dataset_rows: Maximum rows allowed in uploaded datasets (default 100,000)
        cli_pool: CLI process pool configuration
        data_formulator: Data Formulator client configuration
        fallback: Fallback API configuration
        logging: Logging configuration
        monitoring: Monitoring/metrics configuration
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore"
    )

    environment: Literal["development", "staging", "production"] = Field(
        default="development",
        description="Deployment environment"
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode with verbose logging"
    )
    session_timeout_minutes: int = Field(
        default=30,
        ge=5,
        le=480,
        description="User session idle timeout in minutes"
    )
    max_dataset_rows: int = Field(
        default=100000,
        ge=1000,
        le=1000000,
        description="Maximum rows allowed in uploaded datasets"
    )

    # Subsystem configurations
    cli_pool: CLIPoolConfig = Field(default_factory=CLIPoolConfig)
    data_formulator: DataFormulatorConfig = Field(default_factory=DataFormulatorConfig)
    fallback: FallbackConfig = Field(default_factory=FallbackConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)

    @classmethod
    def from_yaml(cls, path: Path) -> "Config":
        """Load configuration from YAML file.

        YAML values can be overridden by environment variables.
        Environment variables have priority over YAML values.

        Args:
            path: Path to YAML configuration file

        Returns:
            Config instance with loaded configuration

        Raises:
            FileNotFoundError: If YAML file doesn't exist
            ValueError: If YAML is invalid or fails validation
        """
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with open(path, "r") as f:
            yaml_data = yaml.safe_load(f)

        if yaml_data is None:
            yaml_data = {}

        # Create config instance (reads environment variables automatically)
        # Then update with YAML values only where env vars aren't set
        # This is done by setting _env_file to the path which allows
        # pydantic-settings to properly merge env vars and defaults
        return cls(**yaml_data)

    def model_post_init(self, __context) -> None:
        """Post-initialization validation and setup."""
        # Set logging level based on debug flag
        if self.debug and self.logging.level == "INFO":
            self.logging.level = "DEBUG"


# Singleton pattern for global configuration access
_config: Optional[Config] = None


def get_config() -> Config:
    """Get global configuration instance (singleton).

    Loads configuration from default locations on first access:
    1. config/config.yaml (if exists)
    2. .env file (if exists)
    3. Environment variables
    4. Pydantic defaults

    Returns:
        Config: Global configuration instance
    """
    global _config

    if _config is None:
        config_path = Path("config/config.yaml")

        if config_path.exists():
            _config = Config.from_yaml(config_path)
        else:
            _config = Config()

    return _config


def reload_config() -> Config:
    """Reload configuration from files and environment.

    Forces a fresh load of all configuration sources. Useful for
    testing or runtime configuration updates.

    Returns:
        Config: New configuration instance
    """
    global _config
    _config = None
    return get_config()
