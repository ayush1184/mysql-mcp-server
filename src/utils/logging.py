"""Logging utilities for MySQL MCP Server."""

import logging
import sys
from typing import Optional
from .config import get_config

_logger: Optional[logging.Logger] = None


def setup_logging() -> logging.Logger:
    """Set up logging configuration."""
    global _logger
    if _logger is not None:
        return _logger

    config = get_config()
    log_level = getattr(logging, config.log_level, logging.INFO)

    # Create logger
    _logger = logging.getLogger("mysql_mcp_server")
    _logger.setLevel(log_level)

    # Remove existing handlers
    _logger.handlers.clear()

    # Create console handler - use stderr so stdout is reserved for MCP JSON-RPC
    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(log_level)

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    # Add handler to logger
    _logger.addHandler(handler)

    return _logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Get a logger instance."""
    if _logger is None:
        setup_logging()
    if name:
        return logging.getLogger(f"mysql_mcp_server.{name}")
    return _logger or setup_logging()
