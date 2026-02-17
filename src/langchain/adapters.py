"""Langchain tool adapters for MySQL MCP Server."""

from typing import List, Any, Optional, Dict
from langchain.tools import BaseTool, StructuredTool
from langchain_core.callbacks import CallbackManagerForToolRun
from pydantic import BaseModel, Field

# Import all MCP tools
from ..tools import (
    # CRUD
    mysql_insert,
    mysql_select,
    mysql_update,
    mysql_delete,
    mysql_upsert,
    # DDL
    mysql_create_table,
    mysql_alter_table,
    mysql_drop_table,
    mysql_create_index,
    mysql_drop_index,
    mysql_create_database,
    mysql_drop_database,
    mysql_create_view,
    # Query
    mysql_execute_query,
    mysql_explain_query,
    mysql_analyze_query,
    mysql_validate_query,
    # Schema
    mysql_list_databases,
    mysql_list_tables,
    mysql_describe_table,
    mysql_get_table_schema,
    mysql_list_columns,
    mysql_list_indexes,
    mysql_list_foreign_keys,
    mysql_get_table_stats,
    # Admin
    mysql_show_processes,
    mysql_show_variables,
    mysql_show_status,
    mysql_optimize_table,
    mysql_analyze_table,
    # Optimization
    mysql_suggest_indexes,
    mysql_get_query_stats,
)


class MySQLToolAdapter(BaseTool):
    """Adapter to convert MCP tools to Langchain tools."""

    def __init__(self, mcp_tool_func, name: str, description: str, args_schema: type):
        """Initialize adapter."""
        super().__init__(
            name=name,
            description=description,
            args_schema=args_schema,
        )
        self.mcp_tool_func = mcp_tool_func

    def _run(
        self,
        *args,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs,
    ) -> str:
        """Run the tool synchronously."""
        import asyncio

        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        result = loop.run_until_complete(self.mcp_tool_func(**kwargs))
        return str(result)

    async def _arun(
        self,
        *args,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kwargs,
    ) -> str:
        """Run the tool asynchronously."""
        result = await self.mcp_tool_func(**kwargs)
        return str(result)


# Define input schemas for Langchain tools
class MySQLInsertInput(BaseModel):
    """Input schema for mysql_insert."""

    table: str = Field(description="Table name")
    data: Dict[str, Any] = Field(description="Dictionary of column names and values")
    database: Optional[str] = Field(None, description="Optional database name")
    on_duplicate_key_update: Optional[Dict[str, Any]] = Field(
        None, description="Optional ON DUPLICATE KEY UPDATE clause"
    )


class MySQLSelectInput(BaseModel):
    """Input schema for mysql_select."""

    table: str = Field(description="Table name")
    columns: Optional[List[str]] = Field(None, description="List of column names")
    where: Optional[str] = Field(None, description="WHERE clause")
    order_by: Optional[str] = Field(None, description="ORDER BY clause")
    limit: Optional[int] = Field(None, description="Maximum number of rows")
    offset: Optional[int] = Field(None, description="Number of rows to skip")
    database: Optional[str] = Field(None, description="Optional database name")


class MySQLExecuteQueryInput(BaseModel):
    """Input schema for mysql_execute_query."""

    query: str = Field(description="SQL query to execute")
    params: Optional[tuple] = Field(None, description="Query parameters")
    database: Optional[str] = Field(None, description="Optional database name")
    read_only: Optional[bool] = Field(None, description="Force read-only mode")


class MySQLDescribeTableInput(BaseModel):
    """Input schema for mysql_describe_table."""

    table: str = Field(description="Table name")
    database: Optional[str] = Field(None, description="Optional database name")


def create_langchain_tools() -> List[BaseTool]:
    """Create Langchain-compatible tools from MCP tools."""
    tools = []

    # CRUD Tools
    tools.append(
        MySQLToolAdapter(
            mysql_insert,
            "mysql_insert",
            "Insert a single row into a MySQL table",
            MySQLInsertInput,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_select,
            "mysql_select",
            "Select data from a MySQL table with filtering and sorting",
            MySQLSelectInput,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_execute_query,
            "mysql_execute_query",
            "Execute an arbitrary SQL query on MySQL database",
            MySQLExecuteQueryInput,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_describe_table,
            "mysql_describe_table",
            "Get detailed table structure including columns, indexes, and foreign keys",
            MySQLDescribeTableInput,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_list_tables,
            "mysql_list_tables",
            "List all tables in a MySQL database",
            BaseModel,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_list_databases,
            "mysql_list_databases",
            "List all MySQL databases",
            BaseModel,
        )
    )

    tools.append(
        MySQLToolAdapter(
            mysql_explain_query,
            "mysql_explain_query",
            "Explain MySQL query execution plan",
            MySQLExecuteQueryInput,
        )
    )

    return tools


def get_sql_database_toolkit():
    """Get Langchain SQLDatabaseToolkit-compatible toolkit."""
    try:
        from langchain_community.utilities import SQLDatabase
        from langchain_community.tools.sql_database.tool import (
            InfoSQLDatabaseTool,
            ListSQLDatabaseTool,
            QuerySQLDatabaseTool,
        )
        from ..utils.config import get_config

        config = get_config()
        connection_string = (
            config.connection_string
            or f"mysql+pymysql://{config.user}:{config.password}@{config.host}:{config.port}/{config.database or ''}"
        )

        db = SQLDatabase.from_uri(connection_string)
        return {
            "db": db,
            "tools": [
                InfoSQLDatabaseTool(db=db),
                ListSQLDatabaseTool(db=db),
                QuerySQLDatabaseTool(db=db),
            ],
        }
    except ImportError:
        # Fallback to MCP tools if langchain_community not available
        return {
            "db": None,
            "tools": create_langchain_tools(),
        }
