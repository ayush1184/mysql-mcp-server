"""Query executor with safety checks and transaction management."""

import time
import aiomysql
from typing import Optional, List, Dict, Any, Tuple
from ..database.connection import get_connection_pool
from ..utils.config import get_config
from ..utils.logging import get_logger
from ..security.validators import validate_query
from ..security.permissions import check_permissions

logger = get_logger("database.query_executor")


class QueryExecutor:
    """Safe query executor with transaction support."""

    def __init__(self, config=None):
        """Initialize query executor."""
        self.config = config or get_config()
        self.pool = get_connection_pool(config)

    async def execute(
        self,
        query: str,
        params: Optional[tuple] = None,
        database: Optional[str] = None,
        read_only: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Execute a query safely."""
        start_time = time.time()

        # Validate query
        validation_result = validate_query(query, self.config)
        if not validation_result["valid"]:
            raise ValueError(f"Query validation failed: {validation_result['error']}")

        # Check permissions
        if not check_permissions(query, self.config, read_only):
            raise PermissionError("Operation not allowed by current configuration")

        # Log query if enabled
        if self.config.log_queries:
            logger.info(f"Executing query: {query[:200]}...")

        try:
            # Execute query
            result = await self.pool.execute(query, params, database)
            execution_time = time.time() - start_time

            return {
                "result": result,
                "execution_time": execution_time,
                "rows_affected": len(result) if isinstance(result, list) else 0,
                "success": True,
            }
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Query execution failed: {e}")
            return {
                "result": None,
                "execution_time": execution_time,
                "rows_affected": 0,
                "success": False,
                "error": str(e),
            }

    async def execute_many(
        self,
        query: str,
        params_list: List[tuple],
        database: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute a query multiple times with different parameters."""
        start_time = time.time()

        # Validate query
        validation_result = validate_query(query, self.config)
        if not validation_result["valid"]:
            raise ValueError(f"Query validation failed: {validation_result['error']}")

        # Check permissions
        if not check_permissions(query, self.config):
            raise PermissionError("Operation not allowed by current configuration")

        try:
            affected_rows = await self.pool.execute_many(query, params_list, database)
            execution_time = time.time() - start_time

            return {
                "affected_rows": affected_rows,
                "execution_time": execution_time,
                "success": True,
            }
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Bulk query execution failed: {e}")
            return {
                "affected_rows": 0,
                "execution_time": execution_time,
                "success": False,
                "error": str(e),
            }

    async def execute_transaction(
        self,
        queries: List[Tuple[str, Optional[tuple]]],
        database: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute multiple queries in a transaction."""
        conn = await self.pool.acquire()
        start_time = time.time()

        try:
            if database:
                await conn.select_db(database)

            await conn.begin()

            results = []
            for query, params in queries:
                # Validate each query
                validation_result = validate_query(query, self.config)
                if not validation_result["valid"]:
                    await conn.rollback()
                    raise ValueError(
                        f"Query validation failed: {validation_result['error']}"
                    )

                # Check permissions
                if not check_permissions(query, self.config):
                    await conn.rollback()
                    raise PermissionError("Operation not allowed by current configuration")

                cursor = await conn.cursor(aiomysql.DictCursor)
                try:
                    await cursor.execute(query, params)
                    result = await cursor.fetchall()
                    results.append(result)
                finally:
                    await cursor.close()

            await conn.commit()
            execution_time = time.time() - start_time

            return {
                "results": results,
                "execution_time": execution_time,
                "success": True,
            }
        except Exception as e:
            await conn.rollback()
            execution_time = time.time() - start_time
            logger.error(f"Transaction failed: {e}")
            return {
                "results": [],
                "execution_time": execution_time,
                "success": False,
                "error": str(e),
            }
        finally:
            await self.pool.release(conn)

    async def explain(self, query: str, database: Optional[str] = None) -> Dict[str, Any]:
        """Explain query execution plan."""
        explain_query = f"EXPLAIN {query}"
        result = await self.execute(explain_query, database=database, read_only=True)
        return result

    async def analyze(self, query: str, database: Optional[str] = None) -> Dict[str, Any]:
        """Analyze query performance."""
        # Execute with profiling enabled
        conn = await self.pool.acquire()
        try:
            if database:
                await conn.select_db(database)

            cursor = await conn.cursor(aiomysql.DictCursor)

            # Enable profiling
            await cursor.execute("SET profiling = 1")
            await cursor.execute(query)
            await cursor.execute("SHOW PROFILES")
            profiles = await cursor.fetchall()

            if profiles:
                profile_id = profiles[-1]["Query_ID"]
                await cursor.execute(f"SHOW PROFILE FOR QUERY {profile_id}")
                profile = await cursor.fetchall()

                await cursor.execute("SET profiling = 0")
                await cursor.close()

                return {
                    "profiles": profiles,
                    "profile": profile,
                    "success": True,
                }
            else:
                await cursor.execute("SET profiling = 0")
                await cursor.close()
                return {"success": False, "error": "No profile data available"}
        except Exception as e:
            logger.error(f"Query analysis failed: {e}")
            return {"success": False, "error": str(e)}
        finally:
            await self.pool.release(conn)
