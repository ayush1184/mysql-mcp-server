"""Configuration management for MySQL MCP Server."""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from dotenv import load_dotenv

# Load environment variables from .env file
# Support MYSQL_ENV_FILE to specify a custom .env file path (useful for per-project configs)
env_file_path = os.getenv("MYSQL_ENV_FILE")
if env_file_path:
    # Resolve relative paths against current working directory
    env_file_path = Path(env_file_path).resolve()
    load_dotenv(env_file_path)
else:
    # Default behavior: load from current working directory
    load_dotenv()


class MySQLConfig(BaseModel):
    """MySQL connection configuration."""

    host: str = Field(default="127.0.0.1", description="MySQL server host")
    port: int = Field(default=3306, description="MySQL server port")
    user: str = Field(default="root", description="MySQL username")
    password: str = Field(default="", description="MySQL password")
    database: Optional[str] = Field(default=None, description="Default database name")
    connection_string: Optional[str] = Field(default=None, description="Full connection string")

    # Connection pool settings
    pool_size: int = Field(default=10, ge=1, le=100, description="Connection pool size")
    max_connections: int = Field(default=100, ge=1, description="Maximum connections")
    query_timeout: int = Field(default=30, ge=1, description="Query timeout in seconds")

    # SSL/TLS settings
    ssl_enabled: bool = Field(default=False, description="Enable SSL/TLS")
    ssl_ca: Optional[str] = Field(default=None, description="SSL CA certificate path")
    ssl_cert: Optional[str] = Field(default=None, description="SSL client certificate path")
    ssl_key: Optional[str] = Field(default=None, description="SSL client key path")

    # Security settings
    read_only: bool = Field(default=False, description="Read-only mode")
    allow_ddl: bool = Field(default=False, description="Allow DDL operations")
    allow_delete: bool = Field(default=False, description="Allow DELETE operations")
    rate_limit: int = Field(default=100, ge=1, description="Queries per minute")

    # Logging settings
    log_queries: bool = Field(default=False, description="Log all queries")
    log_level: str = Field(default="INFO", description="Logging level")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()

    @classmethod
    def from_env(cls) -> "MySQLConfig":
        """Create configuration from environment variables."""
        return cls(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE") or None,
            connection_string=os.getenv("MYSQL_CONNECTION_STRING") or None,
            pool_size=int(os.getenv("MYSQL_POOL_SIZE", "10")),
            max_connections=int(os.getenv("MYSQL_MAX_CONNECTIONS", "100")),
            query_timeout=int(os.getenv("MYSQL_QUERY_TIMEOUT", "30")),
            ssl_enabled=os.getenv("MYSQL_SSL_ENABLED", "false").lower() == "true",
            ssl_ca=os.getenv("MYSQL_SSL_CA") or None,
            ssl_cert=os.getenv("MYSQL_SSL_CERT") or None,
            ssl_key=os.getenv("MYSQL_SSL_KEY") or None,
            read_only=os.getenv("MYSQL_READ_ONLY", "false").lower() == "true",
            allow_ddl=os.getenv("MYSQL_ALLOW_DDL", "false").lower() == "true",
            allow_delete=os.getenv("MYSQL_ALLOW_DELETE", "false").lower() == "true",
            rate_limit=int(os.getenv("MYSQL_RATE_LIMIT", "100")),
            log_queries=os.getenv("MYSQL_LOG_QUERIES", "false").lower() == "true",
            log_level=os.getenv("MYSQL_LOG_LEVEL", "INFO"),
        )


# Global configuration instance
_config: Optional[MySQLConfig] = None


def get_config() -> MySQLConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = MySQLConfig.from_env()
    return _config


def set_config(config: MySQLConfig) -> None:
    """Set the global configuration instance."""
    global _config
    _config = config


# Export Config as alias for MySQLConfig for convenience
Config = MySQLConfig
