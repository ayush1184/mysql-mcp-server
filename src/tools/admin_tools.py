"""Database administration tools for MySQL."""

import aiomysql
from typing import Optional, Dict, Any
from ..database.query_executor import QueryExecutor
from ..database.connection import get_connection_pool
from ..utils.logging import get_logger

logger = get_logger("tools.admin")
executor = QueryExecutor()


async def mysql_show_processes(
    database: Optional[str] = None,
    kill_id: Optional[int] = None,
) -> Dict[str, Any]:
    """Show running MySQL processes.

    Args:
        database: Optional database name
        kill_id: Optional process ID to kill

    Returns:
        Dictionary with process list
    """
    if kill_id:
        query = f"KILL {kill_id}"
        result = await executor.execute(query, None, database)
        return {"killed": kill_id, "success": result["success"]}
    else:
        query = "SHOW PROCESSLIST"
        result = await executor.execute(query, None, database, read_only=True)
        return result


async def mysql_show_variables(
    pattern: Optional[str] = None,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Show MySQL server variables.

    Args:
        pattern: Optional pattern to filter variables (SQL LIKE pattern)
        database: Optional database name

    Returns:
        Dictionary with variables
    """
    if pattern:
        query = f"SHOW VARIABLES LIKE %s"
        result = await executor.execute(query, (pattern,), database, read_only=True)
    else:
        query = "SHOW VARIABLES"
        result = await executor.execute(query, None, database, read_only=True)
    return result


async def mysql_show_status(
    pattern: Optional[str] = None,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Show MySQL server status.

    Args:
        pattern: Optional pattern to filter status variables (SQL LIKE pattern)
        database: Optional database name

    Returns:
        Dictionary with status information
    """
    if pattern:
        query = f"SHOW STATUS LIKE %s"
        result = await executor.execute(query, (pattern,), database, read_only=True)
    else:
        query = "SHOW STATUS"
        result = await executor.execute(query, None, database, read_only=True)
    return result


async def mysql_flush_tables(
    database: Optional[str] = None,
    with_read_lock: bool = False,
) -> Dict[str, Any]:
    """Flush tables.

    Args:
        database: Optional database name
        with_read_lock: Acquire read lock while flushing

    Returns:
        Dictionary with success status
    """
    query = "FLUSH TABLES"
    if with_read_lock:
        query += " WITH READ LOCK"

    result = await executor.execute(query, None, database)
    return result


async def mysql_optimize_table(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Optimize a table.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with optimization results
    """
    query = f"OPTIMIZE TABLE `{table}`"
    result = await executor.execute(query, None, database)
    return result


async def mysql_analyze_table(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Analyze a table to update statistics.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with analysis results
    """
    query = f"ANALYZE TABLE `{table}`"
    result = await executor.execute(query, None, database)
    return result


async def mysql_repair_table(
    table: str,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    """Repair a corrupted table.

    Args:
        table: Table name
        database: Optional database name

    Returns:
        Dictionary with repair results
    """
    query = f"REPAIR TABLE `{table}`"
    result = await executor.execute(query, None, database)
    return result


async def mysql_backup_table(
    table: str,
    database: Optional[str] = None,
    format: str = "SQL",
    output_file: Optional[str] = None,
) -> Dict[str, Any]:
    """Backup table data.

    Args:
        table: Table name
        database: Optional database name
        format: Output format (SQL, CSV, JSON)
        output_file: Optional output file path

    Returns:
        Dictionary with backup data or file path
    """
    # Get table data
    query = f"SELECT * FROM `{table}`"
    result = await executor.execute(query, None, database, read_only=True)

    if not result["success"]:
        return result

    data = result["result"]

    if format.upper() == "SQL":
        # Generate INSERT statements
        if data:
            columns = list(data[0].keys())
            insert_statements = []
            for row in data:
                values = ", ".join([repr(v) for v in row.values()])
                insert_statements.append(
                    f"INSERT INTO `{table}` ({', '.join([f'`{c}`' for c in columns])}) VALUES ({values});"
                )
            backup_data = "\n".join(insert_statements)
        else:
            backup_data = f"-- Table `{table}` is empty\n"

    elif format.upper() == "CSV":
        import csv
        import io
        output = io.StringIO()
        if data:
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        backup_data = output.getvalue()

    elif format.upper() == "JSON":
        import json
        backup_data = json.dumps(data, indent=2, default=str)

    else:
        return {"success": False, "error": f"Unsupported format: {format}"}

    if output_file:
        with open(output_file, "w") as f:
            f.write(backup_data)
        return {"success": True, "file": output_file, "rows": len(data) if data else 0}

    return {"success": True, "data": backup_data, "rows": len(data) if data else 0}


async def mysql_restore_table(
    table: str,
    data: str,
    database: Optional[str] = None,
    format: str = "SQL",
) -> Dict[str, Any]:
    """Restore table data from backup.

    Args:
        table: Table name
        data: Backup data or file path
        database: Optional database name
        format: Input format (SQL, CSV, JSON)

    Returns:
        Dictionary with restore results
    """
    # This is a simplified version - in production, handle file reading and parsing more robustly
    if format.upper() == "SQL":
        # Execute SQL statements
        queries = [q.strip() for q in data.split(";") if q.strip()]
        results = []
        for query in queries:
            result = await executor.execute(query, None, database)
            results.append(result)
        return {"success": all(r["success"] for r in results), "results": results}

    elif format.upper() == "CSV":
        import csv
        import io
        reader = csv.DictReader(io.StringIO(data))
        rows = list(reader)
        if rows:
            columns = list(rows[0].keys())
            placeholders = ", ".join(["%s" for _ in columns])
            query = f"INSERT INTO `{table}` ({', '.join([f'`{c}`' for c in columns])}) VALUES ({placeholders})"
            params_list = [tuple(row.values()) for row in rows]
            result = await executor.execute_many(query, params_list, database)
            return result
        return {"success": True, "rows": 0}

    elif format.upper() == "JSON":
        import json
        rows = json.loads(data)
        if rows:
            columns = list(rows[0].keys())
            placeholders = ", ".join(["%s" for _ in columns])
            query = f"INSERT INTO `{table}` ({', '.join([f'`{c}`' for c in columns])}) VALUES ({placeholders})"
            params_list = [tuple(row.values()) for row in rows]
            result = await executor.execute_many(query, params_list, database)
            return result
        return {"success": True, "rows": 0}

    return {"success": False, "error": f"Unsupported format: {format}"}
