"""Permission checking for database operations."""

from typing import Optional
from ..utils.config import MySQLConfig
from ..utils.logging import get_logger

logger = get_logger("security.permissions")


def check_permissions(
    query: str, config: MySQLConfig, read_only: Optional[bool] = None
) -> bool:
    """Check if query is allowed based on configuration."""
    query_upper = query.upper().strip()

    # Use provided read_only or config default
    effective_read_only = read_only if read_only is not None else config.read_only

    # Check read-only mode
    if effective_read_only:
        write_keywords = [
            "INSERT",
            "UPDATE",
            "DELETE",
            "DROP",
            "CREATE",
            "ALTER",
            "TRUNCATE",
            "REPLACE",
        ]
        for keyword in write_keywords:
            if keyword in query_upper:
                logger.warning(f"Write operation '{keyword}' blocked in read-only mode")
                return False

    # Check DDL permissions
    if not config.allow_ddl:
        ddl_keywords = [
            "CREATE TABLE",
            "ALTER TABLE",
            "DROP TABLE",
            "CREATE DATABASE",
            "DROP DATABASE",
            "CREATE INDEX",
            "DROP INDEX",
            "CREATE VIEW",
            "DROP VIEW",
            "CREATE PROCEDURE",
            "DROP PROCEDURE",
            "CREATE FUNCTION",
            "DROP FUNCTION",
            "CREATE TRIGGER",
            "DROP TRIGGER",
        ]
        for keyword in ddl_keywords:
            if keyword in query_upper:
                logger.warning(f"DDL operation '{keyword}' blocked")
                return False

    # Check DELETE permissions
    if not config.allow_delete and "DELETE" in query_upper:
        logger.warning("DELETE operation blocked")
        return False

    return True


class PermissionChecker:
    """Permission checker with caching and advanced features."""

    def __init__(self, config: MySQLConfig):
        """Initialize permission checker."""
        self.config = config
        self._cache: dict = {}

    def check(self, query: str, read_only: Optional[bool] = None) -> bool:
        """Check permissions for a query."""
        # Simple cache key
        cache_key = (query, read_only)
        if cache_key in self._cache:
            return self._cache[cache_key]

        result = check_permissions(query, self.config, read_only)
        self._cache[cache_key] = result
        return result

    def clear_cache(self) -> None:
        """Clear permission cache."""
        self._cache.clear()
