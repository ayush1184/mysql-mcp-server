"""Query execution and analysis tools for MySQL."""

from typing import Optional, Dict, Any
from ..database.query_executor import QueryExecutor
from ..security.validators import validate_query, analyze_query_complexity
from ..utils.logging import get_logger

logger = get_logger("tools.query")
executor = QueryExecutor()


async def mysql_execute_query(
    query: str,
    params: Optional[tuple] = None,
    database: Optional[str] = None,
    read_only: Optional[bool] = None,
) -> Dict[str, Any]:
    """Execute an arbitrary SQL query.

    Args:
        query: SQL query to execute
        params: Optional tuple of parameters for parameterized queries
        database: Optional database name
        read_only: Force read-only mode (overrides config)

    Returns:
        Dictionary with query results and metadata
    """
    result = await executor.execute(query, params, database, read_only)
    return result


async def mysql_explain_query(
    query: str,
    database: Optional[str] = None,
    format_type: str = "TRADITIONAL",
) -> Dict[str, Any]:
    """Explain query execution plan.

    Args:
        query: SQL query to explain
        database: Optional database name
        format_type: Explain format (TRADITIONAL, JSON, TREE)

    Returns:
        Dictionary with execution plan
    """
    explain_query = f"EXPLAIN {format_type.upper()} {query}"
    result = await executor.execute(explain_query, None, database, read_only=True)
    return result


async def mysql_analyze_query(
    query: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Analyze query performance.

    Args:
        query: SQL query to analyze
        database: Optional database name

    Returns:
        Dictionary with performance analysis
    """
    result = await executor.analyze(query, database)
    complexity = analyze_query_complexity(query)
    result["complexity"] = complexity
    return result


async def mysql_validate_query(
    query: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Validate SQL query syntax and permissions.

    Args:
        query: SQL query to validate
        database: Optional database name

    Returns:
        Dictionary with validation results
    """
    from ..utils.config import get_config

    config = get_config()
    validation = validate_query(query, config)
    complexity = analyze_query_complexity(query)

    return {
        "valid": validation["valid"],
        "error": validation.get("error"),
        "complexity": complexity,
        "read_only_compatible": config.read_only or "SELECT" in query.upper(),
    }
