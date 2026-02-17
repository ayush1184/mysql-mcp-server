"""Query optimization tools for MySQL."""

import aiomysql
from typing import Optional, Dict, Any, List
from ..database.query_executor import QueryExecutor
from ..database.connection import get_connection_pool
from ..utils.logging import get_logger

logger = get_logger("tools.optimization")
executor = QueryExecutor()


async def mysql_suggest_indexes(
    query: str,
    database: Optional[str] = None,
    table: Optional[str] = None,
) -> Dict[str, Any]:
    """Suggest indexes for a query.

    Args:
        query: SQL query to analyze
        database: Optional database name
        table: Optional table name to focus on

    Returns:
        Dictionary with index suggestions
    """
    # Explain the query
    explain_result = await executor.explain(query, database)

    if not explain_result["success"]:
        return explain_result

    explain_data = explain_result["result"]

    suggestions = []
    for row in explain_data:
        # Analyze EXPLAIN output
        if row.get("key") is None and row.get("type") != "const":
            # No index used - suggest index
            possible_keys = row.get("possible_keys", "")
            if not possible_keys:
                # Analyze WHERE clause to suggest index
                # This is simplified - in production, parse SQL properly
                if "WHERE" in query.upper():
                    suggestions.append({
                        "type": "missing_index",
                        "table": row.get("table", table),
                        "reason": "No index used for WHERE clause",
                        "suggestion": "Consider adding index on WHERE clause columns",
                    })

    return {
        "success": True,
        "suggestions": suggestions,
        "explain": explain_data,
    }


async def mysql_analyze_slow_queries(
    database: Optional[str] = None,
    limit: int = 10,
) -> Dict[str, Any]:
    """Analyze slow query log.

    Args:
        database: Optional database name
        limit: Maximum number of queries to return

    Returns:
        Dictionary with slow query analysis
    """
    # Check if slow query log is enabled
    conn = await get_connection_pool().acquire()
    try:
        cursor = await conn.cursor(aiomysql.DictCursor)

        # Get slow query log status
        await cursor.execute("SHOW VARIABLES LIKE 'slow_query_log'")
        slow_log_status = await cursor.fetchone()

        if not slow_log_status or slow_log_status["Value"] != "ON":
            return {
                "success": False,
                "error": "Slow query log is not enabled",
                "hint": "Enable with: SET GLOBAL slow_query_log = 'ON'",
            }

        # Get slow query log file location
        await cursor.execute("SHOW VARIABLES LIKE 'slow_query_log_file'")
        log_file = await cursor.fetchone()

        if log_file:
            # Try to read log file (this requires file system access)
            log_path = log_file["Value"]
            try:
                with open(log_path, "r") as f:
                    lines = f.readlines()
                    # Parse slow query log (simplified - in production use proper parser)
                    queries = []
                    for i, line in enumerate(lines):
                        if "Query_time:" in line:
                            # Extract query time and query
                            parts = line.split("Query_time:")
                            if len(parts) > 1:
                                time_part = parts[1].split()[0]
                                # Find the actual query in following lines
                                query = ""
                                for j in range(i + 1, min(i + 10, len(lines))):
                                    if lines[j].strip() and not lines[j].startswith("#"):
                                        query += lines[j]
                                queries.append({
                                    "query_time": float(time_part),
                                    "query": query.strip(),
                                })

                    # Sort by query time and limit
                    queries.sort(key=lambda x: x["query_time"], reverse=True)
                    queries = queries[:limit]

                    await cursor.close()
                    return {
                        "success": True,
                        "queries": queries,
                        "count": len(queries),
                    }
            except Exception as e:
                await cursor.close()
                return {
                    "success": False,
                    "error": f"Could not read slow query log: {e}",
                }

        await cursor.close()
        return {
            "success": False,
            "error": "Slow query log file not found",
        }
    finally:
        await get_connection_pool().release(conn)


async def mysql_get_query_stats(
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Get query statistics.

    Args:
        database: Optional database name

    Returns:
        Dictionary with query statistics
    """
    conn = await get_connection_pool().acquire()
    try:
        cursor = await conn.cursor(aiomysql.DictCursor)

        # Get various query statistics
        stats = {}

        # Questions (total queries)
        await cursor.execute("SHOW STATUS LIKE 'Questions'")
        questions = await cursor.fetchone()
        if questions:
            stats["total_queries"] = int(questions["Value"])

        # Slow queries
        await cursor.execute("SHOW STATUS LIKE 'Slow_queries'")
        slow_queries = await cursor.fetchone()
        if slow_queries:
            stats["slow_queries"] = int(slow_queries["Value"])

        # Com_select, com_insert, com_update, com_delete
        for op in ["SELECT", "INSERT", "UPDATE", "DELETE"]:
            await cursor.execute(f"SHOW STATUS LIKE 'Com_{op.lower()}'")
            result = await cursor.fetchone()
            if result:
                stats[f"{op.lower()}_count"] = int(result["Value"])

        # Uptime
        await cursor.execute("SHOW STATUS LIKE 'Uptime'")
        uptime = await cursor.fetchone()
        if uptime:
            stats["uptime_seconds"] = int(uptime["Value"])

        await cursor.close()

        return {
            "success": True,
            "stats": stats,
        }
    except Exception as e:
        logger.error(f"Failed to get query stats: {e}")
        return {
            "success": False,
            "error": str(e),
        }
    finally:
        await get_connection_pool().release(conn)
