"""Schema inspection tools for MySQL."""

from typing import Optional, Dict, Any, List
from ..database.schema_inspector import SchemaInspector
from ..utils.logging import get_logger

logger = get_logger("tools.schema")
inspector = SchemaInspector()


async def mysql_list_databases() -> Dict[str, Any]:
    """List all databases.

    Returns:
        Dictionary with list of database names
    """
    databases = await inspector.list_databases()
    return {"databases": databases, "count": len(databases)}


async def mysql_list_tables(
    database: Optional[str] = None,
    include_views: bool = False,
    pattern: Optional[str] = None,
) -> Dict[str, Any]:
    """List tables in a database.

    Args:
        database: Optional database name (uses default if not provided)
        include_views: Include views in the list
        pattern: Optional pattern to filter table names (SQL LIKE pattern)

    Returns:
        Dictionary with list of tables
    """
    tables = await inspector.list_tables(database, include_views)

    if pattern:
        import fnmatch
        tables = [t for t in tables if fnmatch.fnmatch(t["name"], pattern)]

    return {"tables": tables, "count": len(tables)}


async def mysql_describe_table(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Get detailed table structure.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with table structure details
    """
    description = await inspector.describe_table(table, database)
    return description


async def mysql_get_table_schema(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Get complete table schema including CREATE TABLE statement.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with complete schema information
    """
    schema = await inspector.get_table_schema(table, database)
    return schema


async def mysql_list_columns(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """List columns in a table.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with list of columns
    """
    columns = await inspector.list_columns(table, database)
    return {"columns": columns, "count": len(columns)}


async def mysql_list_indexes(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """List indexes on a table.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with list of indexes
    """
    indexes = await inspector.list_indexes(table, database)
    return {"indexes": indexes, "count": len(indexes)}


async def mysql_list_foreign_keys(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """List foreign key relationships.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with list of foreign keys
    """
    foreign_keys = await inspector.list_foreign_keys(table, database)
    return {"foreign_keys": foreign_keys, "count": len(foreign_keys)}


async def mysql_get_table_stats(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Get table statistics.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with table statistics
    """
    stats = await inspector.get_table_stats(table, database)
    return stats
