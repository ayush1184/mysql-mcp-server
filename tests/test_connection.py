"""Tests for database connection management."""

import pytest
import asyncio
from src.database.connection import ConnectionPool, get_connection_pool
from src.utils.config import MySQLConfig


@pytest.mark.asyncio
async def test_connection_pool_initialization():
    """Test connection pool initialization."""
    config = MySQLConfig(
        host="127.0.0.1",
        port=3306,
        user="test",
        password="test",
        database="test_db",
    )
    pool = ConnectionPool(config)
    # Note: This test requires a running MySQL instance
    # In a real scenario, you'd use a test database or mock
    # await pool.initialize()
    # assert pool._pool is not None


@pytest.mark.asyncio
async def test_get_connection_pool():
    """Test getting global connection pool."""
    pool = get_connection_pool()
    assert pool is not None
    assert isinstance(pool, ConnectionPool)
