"""Tests for security validators."""

import pytest
from src.security.validators import validate_query, check_sql_injection, analyze_query_complexity
from src.utils.config import MySQLConfig


def test_check_sql_injection_safe():
    """Test SQL injection check with safe query."""
    query = "SELECT * FROM users WHERE id = %s"
    result = check_sql_injection(query, (1,))
    assert result["safe"] is True


def test_check_sql_injection_unsafe():
    """Test SQL injection check with unsafe query."""
    query = "SELECT * FROM users WHERE id = 1 OR 1=1"
    result = check_sql_injection(query)
    assert result["safe"] is False


def test_validate_query_read_only():
    """Test query validation in read-only mode."""
    config = MySQLConfig(read_only=True)
    query = "INSERT INTO users (name) VALUES ('test')"
    result = validate_query(query, config)
    assert result["valid"] is False
    assert "not allowed" in result["error"].lower()


def test_validate_query_ddl_disabled():
    """Test query validation with DDL disabled."""
    config = MySQLConfig(allow_ddl=False)
    query = "CREATE TABLE test (id INT)"
    result = validate_query(query, config)
    assert result["valid"] is False


def test_analyze_query_complexity():
    """Test query complexity analysis."""
    query = "SELECT * FROM users u JOIN orders o ON u.id = o.user_id WHERE u.age > 25"
    result = analyze_query_complexity(query)
    assert "complexity_score" in result
    assert result["joins"] > 0
