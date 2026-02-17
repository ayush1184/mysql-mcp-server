"""Tool modules for MySQL MCP Server."""

from .crud_tools import (
    mysql_insert,
    mysql_select,
    mysql_update,
    mysql_delete,
    mysql_upsert,
)
from .ddl_tools import (
    mysql_create_table,
    mysql_alter_table,
    mysql_drop_table,
    mysql_create_index,
    mysql_drop_index,
    mysql_create_database,
    mysql_drop_database,
    mysql_create_view,
    mysql_create_procedure,
    mysql_create_function,
    mysql_create_trigger,
)
from .query_tools import (
    mysql_execute_query,
    mysql_explain_query,
    mysql_analyze_query,
    mysql_validate_query,
)
from .schema_tools import (
    mysql_list_databases,
    mysql_list_tables,
    mysql_describe_table,
    mysql_get_table_schema,
    mysql_list_columns,
    mysql_list_indexes,
    mysql_list_foreign_keys,
    mysql_get_table_stats,
)
from .admin_tools import (
    mysql_show_processes,
    mysql_show_variables,
    mysql_show_status,
    mysql_flush_tables,
    mysql_optimize_table,
    mysql_analyze_table,
    mysql_repair_table,
    mysql_backup_table,
    mysql_restore_table,
)
from .optimization_tools import (
    mysql_suggest_indexes,
    mysql_analyze_slow_queries,
    mysql_get_query_stats,
)

__all__ = [
    # CRUD
    "mysql_insert",
    "mysql_select",
    "mysql_update",
    "mysql_delete",
    "mysql_upsert",
    # DDL
    "mysql_create_table",
    "mysql_alter_table",
    "mysql_drop_table",
    "mysql_create_index",
    "mysql_drop_index",
    "mysql_create_database",
    "mysql_drop_database",
    "mysql_create_view",
    "mysql_create_procedure",
    "mysql_create_function",
    "mysql_create_trigger",
    # Query
    "mysql_execute_query",
    "mysql_explain_query",
    "mysql_analyze_query",
    "mysql_validate_query",
    # Schema
    "mysql_list_databases",
    "mysql_list_tables",
    "mysql_describe_table",
    "mysql_get_table_schema",
    "mysql_list_columns",
    "mysql_list_indexes",
    "mysql_list_foreign_keys",
    "mysql_get_table_stats",
    # Admin
    "mysql_show_processes",
    "mysql_show_variables",
    "mysql_show_status",
    "mysql_flush_tables",
    "mysql_optimize_table",
    "mysql_analyze_table",
    "mysql_repair_table",
    "mysql_backup_table",
    "mysql_restore_table",
    # Optimization
    "mysql_suggest_indexes",
    "mysql_analyze_slow_queries",
    "mysql_get_query_stats",
]
