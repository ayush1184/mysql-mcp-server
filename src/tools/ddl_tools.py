"""DDL operation tools for MySQL."""

from typing import Optional, List, Dict, Any
from ..database.query_executor import QueryExecutor
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger("tools.ddl")
executor = QueryExecutor()


async def mysql_create_table(
    table: str,
    columns: List[Dict[str, Any]],
    database: Optional[str] = None,
    primary_key: Optional[List[str]] = None,
    indexes: Optional[List[Dict[str, Any]]] = None,
    foreign_keys: Optional[List[Dict[str, Any]]] = None,
    engine: str = "InnoDB",
    charset: str = "utf8mb4",
    collate: str = "utf8mb4_unicode_ci",
) -> Dict[str, Any]:
    """Create a new table.

    Args:
        table: Table name
        columns: List of column definitions, each with 'name', 'type', and optional 'nullable', 'default', 'auto_increment'
        database: Optional database name
        primary_key: List of column names for primary key
        indexes: List of index definitions
        foreign_keys: List of foreign key definitions
        engine: Storage engine (default: InnoDB)
        charset: Character set (default: utf8mb4)
        collate: Collation (default: utf8mb4_unicode_ci)

    Returns:
        Dictionary with success status
    """
    col_defs = []
    for col in columns:
        col_def = f"`{col['name']}` {col['type']}"
        if not col.get("nullable", True):
            col_def += " NOT NULL"
        if "default" in col:
            col_def += f" DEFAULT {col['default']}"
        if col.get("auto_increment", False):
            col_def += " AUTO_INCREMENT"
        col_defs.append(col_def)

    query = f"CREATE TABLE `{table}` ({', '.join(col_defs)}"

    if primary_key:
        pk_cols = ", ".join([f"`{c}`" for c in primary_key])
        query += f", PRIMARY KEY ({pk_cols})"

    if indexes:
        for idx in indexes:
            idx_cols = ", ".join([f"`{c}`" for c in idx.get("columns", [])])
            idx_type = idx.get("type", "INDEX")
            idx_name = idx.get("name", f"idx_{table}_{idx_cols.replace('`', '').replace(', ', '_')}")
            query += f", {idx_type} `{idx_name}` ({idx_cols})"

    if foreign_keys:
        for fk in foreign_keys:
            fk_name = fk.get("name", f"fk_{table}_{fk['column']}")
            query += f", CONSTRAINT `{fk_name}` FOREIGN KEY (`{fk['column']}`) "
            query += f"REFERENCES `{fk['referenced_table']}` (`{fk['referenced_column']}`)"

    query += f") ENGINE={engine} DEFAULT CHARSET={charset} COLLATE={collate}"

    result = await executor.execute(query, None, database)
    return result


async def mysql_alter_table(
    table: str,
    operation: str,
    definition: Dict[str, Any],
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Alter a table structure.

    Args:
        table: Table name
        operation: Operation type (ADD_COLUMN, DROP_COLUMN, MODIFY_COLUMN, ADD_INDEX, DROP_INDEX, etc.)
        definition: Operation-specific definition
        database: Optional database name

    Returns:
        Dictionary with success status
    """
    query = f"ALTER TABLE `{table}`"

    if operation == "ADD_COLUMN":
        col = definition["column"]
        col_def = f"`{col['name']}` {col['type']}"
        if not col.get("nullable", True):
            col_def += " NOT NULL"
        if "default" in col:
            col_def += f" DEFAULT {col['default']}"
        after = definition.get("after")
        if after:
            col_def += f" AFTER `{after}`"
        query += f" ADD COLUMN {col_def}"

    elif operation == "DROP_COLUMN":
        query += f" DROP COLUMN `{definition['column']}`"

    elif operation == "MODIFY_COLUMN":
        col = definition["column"]
        col_def = f"`{col['name']}` {col['type']}"
        if not col.get("nullable", True):
            col_def += " NOT NULL"
        if "default" in col:
            col_def += f" DEFAULT {col['default']}"
        query += f" MODIFY COLUMN {col_def}"

    elif operation == "ADD_INDEX":
        idx_cols = ", ".join([f"`{c}`" for c in definition.get("columns", [])])
        idx_name = definition.get("name", f"idx_{table}_{idx_cols.replace('`', '').replace(', ', '_')}")
        idx_type = definition.get("type", "INDEX")
        query += f" ADD {idx_type} `{idx_name}` ({idx_cols})"

    elif operation == "DROP_INDEX":
        query += f" DROP INDEX `{definition['index']}`"

    elif operation == "RENAME_COLUMN":
        query += f" RENAME COLUMN `{definition['old_name']}` TO `{definition['new_name']}`"

    elif operation == "RENAME_TABLE":
        query += f" RENAME TO `{definition['new_name']}`"

    else:
        raise ValueError(f"Unknown operation: {operation}")

    result = await executor.execute(query, None, database)
    return result


async def mysql_drop_table(
    table: str,
    database: Optional[str] = None,
    if_exists: bool = True,
    cascade: bool = False,
) -> Dict[str, Any]:
    """Drop a table.

    Args:
        table: Table name
        database: Optional database name
        if_exists: Only drop if table exists
        cascade: Enable CASCADE option

    Returns:
        Dictionary with success status
    """
    query = "DROP TABLE"
    if if_exists:
        query += " IF EXISTS"
    query += f" `{table}`"
    if cascade:
        query += " CASCADE"

    result = await executor.execute(query, None, database)
    return result


async def mysql_create_index(
    table: str,
    index_name: str,
    columns: List[str],
    database: Optional[str] = None,
    unique: bool = False,
    index_type: str = "BTREE",
) -> Dict[str, Any]:
    """Create an index on a table.

    Args:
        table: Table name
        index_name: Index name
        columns: List of column names
        database: Optional database name
        unique: Create unique index
        index_type: Index type (BTREE, HASH, FULLTEXT, SPATIAL)

    Returns:
        Dictionary with success status
    """
    idx_type = "UNIQUE" if unique else ""
    if index_type.upper() == "FULLTEXT":
        idx_type = "FULLTEXT"
    elif index_type.upper() == "SPATIAL":
        idx_type = "SPATIAL"

    cols = ", ".join([f"`{c}`" for c in columns])
    query = f"CREATE {idx_type} INDEX `{index_name}` ON `{table}` ({cols}) USING {index_type}"

    result = await executor.execute(query, None, database)
    return result


async def mysql_drop_index(
    table: str,
    index_name: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Drop an index from a table.

    Args:
        table: Table name
        index_name: Index name
        database: Optional database name

    Returns:
        Dictionary with success status
    """
    query = f"DROP INDEX `{index_name}` ON `{table}`"

    result = await executor.execute(query, None, database)
    return result


async def mysql_create_database(
    database_name: str,
    charset: str = "utf8mb4",
    collate: str = "utf8mb4_unicode_ci",
) -> Dict[str, Any]:
    """Create a new database.

    Args:
        database_name: Database name
        charset: Character set (default: utf8mb4)
        collate: Collation (default: utf8mb4_unicode_ci)

    Returns:
        Dictionary with success status
    """
    query = f"CREATE DATABASE `{database_name}` CHARACTER SET {charset} COLLATE {collate}"

    result = await executor.execute(query)
    return result


async def mysql_drop_database(
    database_name: str,
    if_exists: bool = True,
) -> Dict[str, Any]:
    """Drop a database.

    Args:
        database_name: Database name
        if_exists: Only drop if database exists

    Returns:
        Dictionary with success status
    """
    query = "DROP DATABASE"
    if if_exists:
        query += " IF EXISTS"
    query += f" `{database_name}`"

    result = await executor.execute(query)
    return result


async def mysql_create_view(
    view_name: str,
    query: str,
    database: Optional[str] = None,
    replace: bool = False,
) -> Dict[str, Any]:
    """Create a view.

    Args:
        view_name: View name
        query: SELECT query for the view
        database: Optional database name
        replace: Replace existing view if it exists

    Returns:
        Dictionary with success status
    """
    create_type = "CREATE OR REPLACE" if replace else "CREATE"
    sql_query = f"{create_type} VIEW `{view_name}` AS {query}"

    result = await executor.execute(sql_query, None, database)
    return result


async def mysql_create_procedure(
    procedure_name: str,
    parameters: List[Dict[str, Any]],
    body: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a stored procedure.

    Args:
        procedure_name: Procedure name
        parameters: List of parameter definitions with 'name', 'type', 'direction' (IN/OUT/INOUT)
        body: Procedure body (SQL statements)
        database: Optional database name

    Returns:
        Dictionary with success status
    """
    params = []
    for param in parameters:
        direction = param.get("direction", "IN")
        params.append(f"{direction} `{param['name']}` {param['type']}")

    params_str = ", ".join(params) if params else ""
    query = f"CREATE PROCEDURE `{procedure_name}` ({params_str}) BEGIN {body} END"

    result = await executor.execute(query, None, database)
    return result


async def mysql_create_function(
    function_name: str,
    return_type: str,
    parameters: List[Dict[str, Any]],
    body: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a stored function.

    Args:
        function_name: Function name
        return_type: Return data type
        parameters: List of parameter definitions with 'name' and 'type'
        body: Function body (SQL statements with RETURN)
        database: Optional database name

    Returns:
        Dictionary with success status
    """
    params = []
    for param in parameters:
        params.append(f"`{param['name']}` {param['type']}")

    params_str = ", ".join(params) if params else ""
    query = f"CREATE FUNCTION `{function_name}` ({params_str}) RETURNS {return_type} BEGIN {body} END"

    result = await executor.execute(query, None, database)
    return result


async def mysql_create_trigger(
    trigger_name: str,
    table: str,
    timing: str,
    event: str,
    body: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a trigger.

    Args:
        trigger_name: Trigger name
        table: Table name
        timing: Timing (BEFORE/AFTER)
        event: Event (INSERT/UPDATE/DELETE)
        body: Trigger body (SQL statements)
        database: Optional database name

    Returns:
        Dictionary with success status
    """
    query = f"CREATE TRIGGER `{trigger_name}` {timing} {event} ON `{table}` FOR EACH ROW BEGIN {body} END"

    result = await executor.execute(query, None, database)
    return result
