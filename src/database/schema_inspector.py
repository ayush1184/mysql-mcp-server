"""Schema inspection and discovery for MySQL databases."""

from typing import List, Dict, Any, Optional
from ..database.connection import get_connection_pool
from ..utils.logging import get_logger

logger = get_logger("database.schema_inspector")


class SchemaInspector:
    """MySQL schema inspector."""

    def __init__(self, config=None):
        """Initialize schema inspector."""
        self.pool = get_connection_pool(config)

    async def list_databases(self) -> List[str]:
        """List all databases."""
        result = await self.pool.execute("SHOW DATABASES")
        return [row["Database"] for row in result]

    async def list_tables(
        self, database: Optional[str] = None, include_views: bool = False
    ) -> List[Dict[str, Any]]:
        """List tables in a database."""
        if database:
            query = f"SHOW TABLES FROM `{database}`"
        else:
            query = "SHOW TABLES"

        result = await self.pool.execute(query, database=database)
        table_key = list(result[0].keys())[0] if result else None

        tables = []
        for row in result:
            table_name = row[table_key]
            tables.append({"name": table_name, "database": database})

        # Include views if requested
        if include_views:
            views = await self.list_views(database)
            tables.extend(views)

        return tables

    async def list_views(self, database: Optional[str] = None) -> List[Dict[str, Any]]:
        """List views in a database."""
        query = """
            SELECT TABLE_NAME as name, TABLE_SCHEMA as database
            FROM information_schema.VIEWS
        """
        if database:
            query += f" WHERE TABLE_SCHEMA = '{database}'"

        result = await self.pool.execute(query, database=database)
        return [
            {"name": row["name"], "database": row["database"], "type": "view"}
            for row in result
        ]

    async def describe_table(
        self, table_name: str, database: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get detailed table structure."""
        if database:
            query = f"DESCRIBE `{database}`.`{table_name}`"
        else:
            query = f"DESCRIBE `{table_name}`"

        columns = await self.pool.execute(query, database=database)

        # Get additional information
        indexes = await self.list_indexes(table_name, database)
        foreign_keys = await self.list_foreign_keys(table_name, database)
        table_stats = await self.get_table_stats(table_name, database)

        return {
            "name": table_name,
            "database": database,
            "columns": columns,
            "indexes": indexes,
            "foreign_keys": foreign_keys,
            "stats": table_stats,
        }

    async def get_table_schema(
        self, table_name: str, database: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get complete table schema including CREATE TABLE statement."""
        if database:
            query = f"SHOW CREATE TABLE `{database}`.`{table_name}`"
        else:
            query = f"SHOW CREATE TABLE `{table_name}`"

        result = await self.pool.execute(query, database=database)
        if not result:
            raise ValueError(f"Table {table_name} not found")

        create_key = "Create Table" if "Create Table" in result[0] else "Create View"
        create_statement = result[0][create_key]

        # Get column information
        columns = await self.list_columns(table_name, database)

        return {
            "name": table_name,
            "database": database,
            "create_statement": create_statement,
            "columns": columns,
        }

    async def list_columns(
        self, table_name: str, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List columns in a table."""
        query = """
            SELECT 
                COLUMN_NAME as name,
                COLUMN_TYPE as type,
                IS_NULLABLE as nullable,
                COLUMN_KEY as key,
                COLUMN_DEFAULT as default_value,
                EXTRA as extra
            FROM information_schema.COLUMNS
            WHERE TABLE_NAME = %s
        """
        params = (table_name,)

        if database:
            query += " AND TABLE_SCHEMA = %s"
            params = (table_name, database)

        result = await self.pool.execute(query, params, database=database)
        return result

    async def list_indexes(
        self, table_name: str, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List indexes on a table."""
        if database:
            query = f"SHOW INDEXES FROM `{database}`.`{table_name}`"
        else:
            query = f"SHOW INDEXES FROM `{table_name}`"

        result = await self.pool.execute(query, database=database)
        return result

    async def list_foreign_keys(
        self, table_name: str, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List foreign key relationships."""
        query = """
            SELECT 
                CONSTRAINT_NAME as constraint_name,
                TABLE_NAME as table_name,
                COLUMN_NAME as column_name,
                REFERENCED_TABLE_NAME as referenced_table,
                REFERENCED_COLUMN_NAME as referenced_column
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_NAME = %s
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        params = (table_name,)

        if database:
            query += " AND TABLE_SCHEMA = %s"
            params = (table_name, database)

        result = await self.pool.execute(query, params, database=database)
        return result

    async def get_table_stats(
        self, table_name: str, database: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get table statistics."""
        if database:
            query = f"""
                SELECT 
                    TABLE_ROWS as row_count,
                    DATA_LENGTH as data_length,
                    INDEX_LENGTH as index_length,
                    DATA_FREE as data_free,
                    UPDATE_TIME as update_time
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            """
            params = (database, table_name)
        else:
            query = f"""
                SELECT 
                    TABLE_ROWS as row_count,
                    DATA_LENGTH as data_length,
                    INDEX_LENGTH as index_length,
                    DATA_FREE as data_free,
                    UPDATE_TIME as update_time
                FROM information_schema.TABLES
                WHERE TABLE_NAME = %s
            """
            params = (table_name,)

        result = await self.pool.execute(query, params, database=database)
        return result[0] if result else {}

    async def list_procedures(
        self, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List stored procedures."""
        query = """
            SELECT 
                ROUTINE_NAME as name,
                ROUTINE_TYPE as type,
                CREATED as created
            FROM information_schema.ROUTINES
            WHERE ROUTINE_TYPE = 'PROCEDURE'
        """
        if database:
            query += " AND ROUTINE_SCHEMA = %s"
            params = (database,)
        else:
            params = None

        result = await self.pool.execute(query, params, database=database)
        return result

    async def list_functions(
        self, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List stored functions."""
        query = """
            SELECT 
                ROUTINE_NAME as name,
                ROUTINE_TYPE as type,
                CREATED as created
            FROM information_schema.ROUTINES
            WHERE ROUTINE_TYPE = 'FUNCTION'
        """
        if database:
            query += " AND ROUTINE_SCHEMA = %s"
            params = (database,)
        else:
            params = None

        result = await self.pool.execute(query, params, database=database)
        return result

    async def list_triggers(
        self, database: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List triggers."""
        query = """
            SELECT 
                TRIGGER_NAME as name,
                EVENT_MANIPULATION as event,
                EVENT_OBJECT_TABLE as table_name,
                ACTION_TIMING as timing,
                ACTION_STATEMENT as statement
            FROM information_schema.TRIGGERS
        """
        if database:
            query += " WHERE TRIGGER_SCHEMA = %s"
            params = (database,)
        else:
            params = None

        result = await self.pool.execute(query, params, database=database)
        return result
