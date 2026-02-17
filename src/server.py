"""Main FastMCP server for MySQL MCP Server."""

import asyncio
from mcp.server.fastmcp import FastMCP
from .utils.config import get_config
from .utils.logging import get_logger, setup_logging
from .database.connection import get_connection_pool

# Import all tools with aliases to avoid naming conflicts
from .tools import (
    # CRUD
    mysql_insert as _mysql_insert,
    mysql_select as _mysql_select,
    mysql_update as _mysql_update,
    mysql_delete as _mysql_delete,
    mysql_upsert as _mysql_upsert,
    # DDL
    mysql_create_table as _mysql_create_table,
    mysql_alter_table as _mysql_alter_table,
    mysql_drop_table as _mysql_drop_table,
    mysql_create_index as _mysql_create_index,
    mysql_drop_index as _mysql_drop_index,
    mysql_create_database as _mysql_create_database,
    mysql_drop_database as _mysql_drop_database,
    mysql_create_view as _mysql_create_view,
    mysql_create_procedure as _mysql_create_procedure,
    mysql_create_function as _mysql_create_function,
    mysql_create_trigger as _mysql_create_trigger,
    # Query
    mysql_execute_query as _mysql_execute_query,
    mysql_explain_query as _mysql_explain_query,
    mysql_analyze_query as _mysql_analyze_query,
    mysql_validate_query as _mysql_validate_query,
    # Schema
    mysql_list_databases as _mysql_list_databases,
    mysql_list_tables as _mysql_list_tables,
    mysql_describe_table as _mysql_describe_table,
    mysql_get_table_schema as _mysql_get_table_schema,
    mysql_list_columns as _mysql_list_columns,
    mysql_list_indexes as _mysql_list_indexes,
    mysql_list_foreign_keys as _mysql_list_foreign_keys,
    mysql_get_table_stats as _mysql_get_table_stats,
    # Admin
    mysql_show_processes as _mysql_show_processes,
    mysql_show_variables as _mysql_show_variables,
    mysql_show_status as _mysql_show_status,
    mysql_flush_tables as _mysql_flush_tables,
    mysql_optimize_table as _mysql_optimize_table,
    mysql_analyze_table as _mysql_analyze_table,
    mysql_repair_table as _mysql_repair_table,
    mysql_backup_table as _mysql_backup_table,
    mysql_restore_table as _mysql_restore_table,
    # Optimization
    mysql_suggest_indexes as _mysql_suggest_indexes,
    mysql_analyze_slow_queries as _mysql_analyze_slow_queries,
    mysql_get_query_stats as _mysql_get_query_stats,
)

# Setup logging
setup_logging()
logger = get_logger("server")

# Create FastMCP server instance
mcp = FastMCP("MySQL MCP Server")

# Initialize connection pool on startup
async def initialize_pool():
    """Initialize connection pool on server startup."""
    logger.info("Initializing MySQL MCP Server...")
    config = get_config()
    pool = get_connection_pool(config)
    await pool.initialize()
    logger.info("MySQL MCP Server initialized successfully")


# Register CRUD tools
@mcp.tool()
async def mysql_insert(
    table: str,
    data: dict,
    database: str = None,
    on_duplicate_key_update: dict = None,
) -> dict:
    """Insert a single row into a MySQL table."""
    return await _mysql_insert(table, data, database, on_duplicate_key_update)


@mcp.tool()
async def mysql_select(
    table: str,
    columns: list = None,
    where: str = None,
    order_by: str = None,
    limit: int = None,
    offset: int = None,
    database: str = None,
) -> dict:
    """Select data from a MySQL table with filtering and sorting."""
    return await _mysql_select(table, columns, where, order_by, limit, offset, database)


@mcp.tool()
async def mysql_update(
    table: str,
    data: dict,
    where: str,
    database: str = None,
) -> dict:
    """Update rows in a MySQL table."""
    return await _mysql_update(table, data, where, database)


@mcp.tool()
async def mysql_delete(
    table: str,
    where: str,
    database: str = None,
) -> dict:
    """Delete rows from a MySQL table."""
    return await _mysql_delete(table, where, database)


@mcp.tool()
async def mysql_upsert(
    table: str,
    data: dict,
    update_data: dict = None,
    database: str = None,
) -> dict:
    """Insert or update a row (upsert operation)."""
    return await _mysql_upsert(table, data, update_data, database)


# Register DDL tools
@mcp.tool()
async def mysql_create_table(
    table: str,
    columns: list,
    database: str = None,
    primary_key: list = None,
    indexes: list = None,
    foreign_keys: list = None,
    engine: str = "InnoDB",
    charset: str = "utf8mb4",
    collate: str = "utf8mb4_unicode_ci",
) -> dict:
    """Create a new MySQL table."""
    return await _mysql_create_table(
        table, columns, database, primary_key, indexes, foreign_keys, engine, charset, collate
    )


@mcp.tool()
async def mysql_alter_table(
    table: str,
    operation: str,
    definition: dict,
    database: str = None,
) -> dict:
    """Alter a MySQL table structure."""
    return await _mysql_alter_table(table, operation, definition, database)


@mcp.tool()
async def mysql_drop_table(
    table: str,
    database: str = None,
    if_exists: bool = True,
    cascade: bool = False,
) -> dict:
    """Drop a MySQL table."""
    return await _mysql_drop_table(table, database, if_exists, cascade)


@mcp.tool()
async def mysql_create_index(
    table: str,
    index_name: str,
    columns: list,
    database: str = None,
    unique: bool = False,
    index_type: str = "BTREE",
) -> dict:
    """Create an index on a MySQL table."""
    return await _mysql_create_index(table, index_name, columns, database, unique, index_type)


@mcp.tool()
async def mysql_drop_index(
    table: str,
    index_name: str,
    database: str = None,
) -> dict:
    """Drop an index from a MySQL table."""
    return await _mysql_drop_index(table, index_name, database)


@mcp.tool()
async def mysql_create_database(
    database_name: str,
    charset: str = "utf8mb4",
    collate: str = "utf8mb4_unicode_ci",
) -> dict:
    """Create a new MySQL database."""
    return await _mysql_create_database(database_name, charset, collate)


@mcp.tool()
async def mysql_drop_database(
    database_name: str,
    if_exists: bool = True,
) -> dict:
    """Drop a MySQL database."""
    return await _mysql_drop_database(database_name, if_exists)


@mcp.tool()
async def mysql_create_view(
    view_name: str,
    query: str,
    database: str = None,
    replace: bool = False,
) -> dict:
    """Create a MySQL view."""
    return await _mysql_create_view(view_name, query, database, replace)


@mcp.tool()
async def mysql_create_procedure(
    procedure_name: str,
    parameters: list,
    body: str,
    database: str = None,
) -> dict:
    """Create a MySQL stored procedure."""
    return await _mysql_create_procedure(procedure_name, parameters, body, database)


@mcp.tool()
async def mysql_create_function(
    function_name: str,
    return_type: str,
    parameters: list,
    body: str,
    database: str = None,
) -> dict:
    """Create a MySQL stored function."""
    return await _mysql_create_function(function_name, return_type, parameters, body, database)


@mcp.tool()
async def mysql_create_trigger(
    trigger_name: str,
    table: str,
    timing: str,
    event: str,
    body: str,
    database: str = None,
) -> dict:
    """Create a MySQL trigger."""
    return await _mysql_create_trigger(trigger_name, table, timing, event, body, database)


# Register Query tools
@mcp.tool()
async def mysql_execute_query(
    query: str,
    params: tuple = None,
    database: str = None,
    read_only: bool = None,
) -> dict:
    """Execute an arbitrary SQL query on MySQL database."""
    return await _mysql_execute_query(query, params, database, read_only)


@mcp.tool()
async def mysql_explain_query(
    query: str,
    database: str = None,
    format_type: str = "TRADITIONAL",
) -> dict:
    """Explain MySQL query execution plan."""
    return await _mysql_explain_query(query, database, format_type)


@mcp.tool()
async def mysql_analyze_query(
    query: str,
    database: str = None,
) -> dict:
    """Analyze MySQL query performance."""
    return await _mysql_analyze_query(query, database)


@mcp.tool()
async def mysql_validate_query(
    query: str,
    database: str = None,
) -> dict:
    """Validate SQL query syntax and permissions."""
    return await _mysql_validate_query(query, database)


# Register Schema tools
@mcp.tool()
async def mysql_list_databases() -> dict:
    """List all MySQL databases."""
    return await _mysql_list_databases()


@mcp.tool()
async def mysql_list_tables(
    database: str = None,
    include_views: bool = False,
    pattern: str = None,
) -> dict:
    """List tables in a MySQL database."""
    return await _mysql_list_tables(database, include_views, pattern)


@mcp.tool()
async def mysql_describe_table(
    table: str,
    database: str = None,
) -> dict:
    """Get detailed MySQL table structure."""
    return await _mysql_describe_table(table, database)


@mcp.tool()
async def mysql_get_table_schema(
    table: str,
    database: str = None,
) -> dict:
    """Get complete MySQL table schema including CREATE TABLE statement."""
    return await _mysql_get_table_schema(table, database)


@mcp.tool()
async def mysql_list_columns(
    table: str,
    database: str = None,
) -> dict:
    """List columns in a MySQL table."""
    return await _mysql_list_columns(table, database)


@mcp.tool()
async def mysql_list_indexes(
    table: str,
    database: str = None,
) -> dict:
    """List indexes on a MySQL table."""
    return await _mysql_list_indexes(table, database)


@mcp.tool()
async def mysql_list_foreign_keys(
    table: str,
    database: str = None,
) -> dict:
    """List foreign key relationships for a MySQL table."""
    return await _mysql_list_foreign_keys(table, database)


@mcp.tool()
async def mysql_get_table_stats(
    table: str,
    database: str = None,
) -> dict:
    """Get MySQL table statistics."""
    return await _mysql_get_table_stats(table, database)


# Register Admin tools
@mcp.tool()
async def mysql_show_processes(
    database: str = None,
    kill_id: int = None,
) -> dict:
    """Show running MySQL processes or kill a process."""
    return await _mysql_show_processes(database, kill_id)


@mcp.tool()
async def mysql_show_variables(
    pattern: str = None,
    database: str = None,
) -> dict:
    """Show MySQL server variables."""
    return await _mysql_show_variables(pattern, database)


@mcp.tool()
async def mysql_show_status(
    pattern: str = None,
    database: str = None,
) -> dict:
    """Show MySQL server status."""
    return await _mysql_show_status(pattern, database)


@mcp.tool()
async def mysql_flush_tables(
    database: str = None,
    with_read_lock: bool = False,
) -> dict:
    """Flush MySQL tables."""
    return await _mysql_flush_tables(database, with_read_lock)


@mcp.tool()
async def mysql_optimize_table(
    table: str,
    database: str = None,
) -> dict:
    """Optimize a MySQL table."""
    return await _mysql_optimize_table(table, database)


@mcp.tool()
async def mysql_analyze_table(
    table: str,
    database: str = None,
) -> dict:
    """Analyze a MySQL table to update statistics."""
    return await _mysql_analyze_table(table, database)


@mcp.tool()
async def mysql_repair_table(
    table: str,
    database: str = None,
) -> dict:
    """Repair a corrupted MySQL table."""
    return await _mysql_repair_table(table, database)


@mcp.tool()
async def mysql_backup_table(
    table: str,
    database: str = None,
    format: str = "SQL",
    output_file: str = None,
) -> dict:
    """Backup MySQL table data."""
    return await _mysql_backup_table(table, database, format, output_file)


@mcp.tool()
async def mysql_restore_table(
    table: str,
    data: str,
    database: str = None,
    format: str = "SQL",
) -> dict:
    """Restore MySQL table data from backup."""
    return await _mysql_restore_table(table, data, database, format)


# Register Optimization tools
@mcp.tool()
async def mysql_suggest_indexes(
    query: str,
    database: str = None,
    table: str = None,
) -> dict:
    """Suggest indexes for a MySQL query."""
    return await _mysql_suggest_indexes(query, database, table)


@mcp.tool()
async def mysql_analyze_slow_queries(
    database: str = None,
    limit: int = 10,
) -> dict:
    """Analyze MySQL slow query log."""
    return await _mysql_analyze_slow_queries(database, limit)


@mcp.tool()
async def mysql_get_query_stats(
    database: str = None,
) -> dict:
    """Get MySQL query statistics."""
    return await _mysql_get_query_stats(database)


def main():
    """Main entry point for the server."""
    logger.info("Starting MySQL MCP Server...")
    # Do not initialize the pool here: asyncio.run() would create a separate event
    # loop that closes after init, and the pool would be bound to that closed loop.
    # The pool initializes lazily on first tool use (in the MCP server's event loop).
    mcp.run()


if __name__ == "__main__":
    main()
