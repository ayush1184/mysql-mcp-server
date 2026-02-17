"""CRUD operation tools for MySQL."""

from typing import Optional, List, Dict, Any
from ..database.query_executor import QueryExecutor
from ..database.connection import get_connection_pool
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger("tools.crud")
executor = QueryExecutor()


async def mysql_insert(
    table: str,
    data: Dict[str, Any],
    database: Optional[str] = None,
    on_duplicate_key_update: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Insert a single row into a table.

    Args:
        table: Table name
        data: Dictionary of column names and values
        database: Optional database name (uses default if not provided)
        on_duplicate_key_update: Optional dictionary for ON DUPLICATE KEY UPDATE clause

    Returns:
        Dictionary with insert_id and affected_rows
    """
    columns = ", ".join([f"`{k}`" for k in data.keys()])
    placeholders = ", ".join(["%s" for _ in data.values()])
    values = tuple(data.values())

    query = f"INSERT INTO `{table}` ({columns}) VALUES ({placeholders})"

    if on_duplicate_key_update:
        update_clause = ", ".join([f"`{k}` = %s" for k in on_duplicate_key_update.keys()])
        query += f" ON DUPLICATE KEY UPDATE {update_clause}"
        values += tuple(on_duplicate_key_update.values())

    result = await executor.execute(query, values, database)
    if result["success"]:
        # Get last insert ID
        conn = await get_connection_pool().acquire()
        try:
            cursor = await conn.cursor()
            await cursor.execute("SELECT LAST_INSERT_ID()")
            insert_id = await cursor.fetchone()
            await cursor.close()
            return {
                "success": True,
                "insert_id": insert_id[0] if insert_id else None,
                "affected_rows": result["rows_affected"],
            }
        finally:
            await get_connection_pool().release(conn)
    return result


async def mysql_select(
    table: str,
    columns: Optional[List[str]] = None,
    where: Optional[str] = None,
    order_by: Optional[str] = None,
    limit: Optional[int] = None,
    offset: Optional[int] = None,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Select data from a table.

    Args:
        table: Table name
        columns: List of column names (defaults to all columns)
        where: WHERE clause (without WHERE keyword)
        order_by: ORDER BY clause (without ORDER BY keyword)
        limit: Maximum number of rows to return
        offset: Number of rows to skip
        database: Optional database name

    Returns:
        Dictionary with results and metadata
    """
    cols = ", ".join([f"`{c}`" for c in columns]) if columns else "*"
    query = f"SELECT {cols} FROM `{table}`"

    params = []

    if where:
        query += f" WHERE {where}"
        # Extract parameters from where clause if needed
        # This is a simplified version - in production, use proper parameterization

    if order_by:
        query += f" ORDER BY {order_by}"

    if limit:
        query += f" LIMIT {limit}"
        if offset:
            query += f" OFFSET {offset}"

    result = await executor.execute(query, tuple(params) if params else None, database, read_only=True)
    return result


async def mysql_update(
    table: str,
    data: Dict[str, Any],
    where: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Update rows in a table.

    Args:
        table: Table name
        data: Dictionary of column names and new values
        where: WHERE clause (without WHERE keyword)
        database: Optional database name

    Returns:
        Dictionary with affected_rows
    """
    set_clause = ", ".join([f"`{k}` = %s" for k in data.keys()])
    values = tuple(data.values())

    query = f"UPDATE `{table}` SET {set_clause} WHERE {where}"

    result = await executor.execute(query, values, database)
    return result


async def mysql_delete(
    table: str,
    where: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Delete rows from a table.

    Args:
        table: Table name
        where: WHERE clause (without WHERE keyword)
        database: Optional database name

    Returns:
        Dictionary with affected_rows
    """
    query = f"DELETE FROM `{table}` WHERE {where}"

    result = await executor.execute(query, None, database)
    return result


async def mysql_upsert(
    table: str,
    data: Dict[str, Any],
    update_data: Optional[Dict[str, Any]] = None,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Insert or update a row (upsert operation).

    Args:
        table: Table name
        data: Dictionary of column names and values for INSERT
        update_data: Dictionary of column names and values for UPDATE (defaults to data)
        database: Optional database name

    Returns:
        Dictionary with insert_id and affected_rows
    """
    if update_data is None:
        update_data = data

    return await mysql_insert(
        table, data, database, on_duplicate_key_update=update_data
    )
