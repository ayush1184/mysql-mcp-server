"""Connection pool management for MySQL."""

import asyncio
from typing import Optional, Dict, Any
import aiomysql
from pymysql import err as mysql_errors
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger("database.connection")


class ConnectionPool:
    """MySQL connection pool manager."""

    def __init__(self, config=None):
        """Initialize connection pool."""
        self.config = config or get_config()
        self._pool: Optional[aiomysql.Pool] = None
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        """Initialize the connection pool."""
        if self._pool is not None:
            return

        async with self._lock:
            if self._pool is not None:
                return

            try:
                # Build SSL configuration if enabled
                ssl_config = None
                if self.config.ssl_enabled:
                    ssl_config = {}
                    if self.config.ssl_ca:
                        ssl_config["ca"] = self.config.ssl_ca
                    if self.config.ssl_cert:
                        ssl_config["cert"] = self.config.ssl_cert
                    if self.config.ssl_key:
                        ssl_config["key"] = self.config.ssl_key

                # Parse connection string if provided
                if self.config.connection_string:
                    # Simple parsing - can be enhanced
                    # Format: mysql://user:password@host:port/database
                    import re
                    match = re.match(
                        r"mysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)",
                        self.config.connection_string,
                    )
                    if match:
                        user, password, host, port, database = match.groups()
                        self.config.user = user
                        self.config.password = password
                        self.config.host = host
                        self.config.port = int(port)
                        self.config.database = database

                self._pool = await aiomysql.create_pool(
                    host=self.config.host,
                    port=self.config.port,
                    user=self.config.user,
                    password=self.config.password,
                    db=self.config.database,
                    minsize=1,
                    maxsize=self.config.pool_size,
                    ssl=ssl_config if ssl_config else None,
                    autocommit=True,
                    connect_timeout=self.config.query_timeout,
                )
                logger.info(
                    f"Connection pool initialized: {self.config.host}:{self.config.port}"
                )
            except Exception as e:
                logger.error(f"Failed to initialize connection pool: {e}")
                raise

    async def acquire(self) -> aiomysql.Connection:
        """Acquire a connection from the pool."""
        if self._pool is None:
            await self.initialize()
        return await self._pool.acquire()

    async def release(self, conn: aiomysql.Connection) -> None:
        """Release a connection back to the pool."""
        if self._pool:
            self._pool.release(conn)

    async def execute(
        self, query: str, params: Optional[tuple] = None, database: Optional[str] = None
    ) -> Any:
        """Execute a query using a connection from the pool."""
        conn = await self.acquire()
        try:
            if database:
                await conn.select_db(database)
            cursor = await conn.cursor(aiomysql.DictCursor)
            try:
                await cursor.execute(query, params)
                result = await cursor.fetchall()
                return result
            finally:
                await cursor.close()
        finally:
            await self.release(conn)

    async def execute_many(
        self, query: str, params_list: list, database: Optional[str] = None
    ) -> int:
        """Execute a query multiple times with different parameters."""
        conn = await self.acquire()
        try:
            if database:
                await conn.select_db(database)
            cursor = await conn.cursor()
            try:
                affected_rows = await cursor.executemany(query, params_list)
                await conn.commit()
                return affected_rows
            finally:
                await cursor.close()
        finally:
            await self.release(conn)

    async def close(self) -> None:
        """Close the connection pool."""
        if self._pool:
            self._pool.close()
            await self._pool.wait_closed()
            self._pool = None
            logger.info("Connection pool closed")

    async def health_check(self) -> bool:
        """Check if the connection pool is healthy."""
        try:
            conn = await self.acquire()
            try:
                cursor = await conn.cursor()
                await cursor.execute("SELECT 1")
                await cursor.fetchone()
                await cursor.close()
                return True
            finally:
                await self.release(conn)
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    def __del__(self):
        """Cleanup on deletion."""
        if self._pool:
            # Note: This won't work properly in async context
            # Should be called explicitly with await close()
            pass


# Global connection pool instance
_pool: Optional[ConnectionPool] = None


def get_connection_pool(config=None) -> ConnectionPool:
    """Get the global connection pool instance."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(config)
    return _pool
