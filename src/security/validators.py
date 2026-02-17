"""SQL query validation and security checks."""

import re
from typing import Dict, Any, Optional, List
from ..utils.config import MySQLConfig
from ..utils.logging import get_logger

logger = get_logger("security.validators")

# SQL keywords that are considered dangerous
DANGEROUS_KEYWORDS = [
    "DROP DATABASE",
    "DROP SCHEMA",
    "TRUNCATE",
    "DELETE FROM",
    "DROP TABLE",
    "ALTER TABLE",
    "CREATE TABLE",
    "CREATE DATABASE",
    "CREATE SCHEMA",
    "DROP INDEX",
    "CREATE INDEX",
    "GRANT",
    "REVOKE",
    "FLUSH",
    "SHUTDOWN",
    "KILL",
]

# Read-only keywords (safe for read-only mode)
READ_ONLY_KEYWORDS = ["SELECT", "SHOW", "DESCRIBE", "EXPLAIN", "DESC"]


def check_sql_injection(query: str, params: Optional[tuple] = None) -> Dict[str, Any]:
    """Check for potential SQL injection attacks."""
    # Check for common SQL injection patterns
    injection_patterns = [
        r"(--|#|/\*|\*/)",  # Comments
        r"(\bor\b|\band\b).*?=.*?=",  # OR/AND injection
        r"('|;|\\)",  # Quote and semicolon injection
        r"(union|UNION).*?(select|SELECT)",  # UNION injection
        r"(exec|EXEC|execute|EXECUTE)",  # Command execution
    ]

    for pattern in injection_patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return {
                "safe": False,
                "reason": f"Potential SQL injection detected: {pattern}",
            }

    # If params are provided, ensure query uses parameterized queries
    if params and not re.search(r"%s|\?|:[\w]+", query):
        # Query doesn't appear to use parameters
        if re.search(r"'[^']*'", query):
            return {
                "safe": False,
                "reason": "Query contains string literals but no parameters",
            }

    return {"safe": True}


def validate_query(query: str, config: MySQLConfig) -> Dict[str, Any]:
    """Validate a SQL query based on configuration."""
    query_upper = query.upper().strip()

    # Check for SQL injection
    injection_check = check_sql_injection(query)
    if not injection_check["safe"]:
        return {
            "valid": False,
            "error": injection_check["reason"],
        }

    # Check read-only mode
    if config.read_only:
        # Check if query contains any write operations
        write_keywords = [
            "INSERT",
            "UPDATE",
            "DELETE",
            "DROP",
            "CREATE",
            "ALTER",
            "TRUNCATE",
            "REPLACE",
        ]
        for keyword in write_keywords:
            if keyword in query_upper:
                return {
                    "valid": False,
                    "error": f"Write operation '{keyword}' not allowed in read-only mode",
                }

    # Check DDL permissions
    if not config.allow_ddl:
        ddl_keywords = [
            "CREATE TABLE",
            "ALTER TABLE",
            "DROP TABLE",
            "CREATE DATABASE",
            "DROP DATABASE",
            "CREATE INDEX",
            "DROP INDEX",
            "CREATE VIEW",
            "DROP VIEW",
        ]
        for keyword in ddl_keywords:
            if keyword in query_upper:
                return {
                    "valid": False,
                    "error": f"DDL operation '{keyword}' not allowed",
                }

    # Check DELETE permissions
    if not config.allow_delete and "DELETE" in query_upper:
        return {
            "valid": False,
            "error": "DELETE operation not allowed",
        }

    # Basic syntax validation (simple check)
    if not query_upper:
        return {
            "valid": False,
            "error": "Empty query",
        }

    return {"valid": True}


def analyze_query_complexity(query: str) -> Dict[str, Any]:
    """Analyze query complexity."""
    complexity_score = 0

    # Count JOINs
    joins = len(re.findall(r"\bJOIN\b", query, re.IGNORECASE))
    complexity_score += joins * 2

    # Count subqueries
    subqueries = len(re.findall(r"\(.*?SELECT.*?\)", query, re.IGNORECASE | re.DOTALL))
    complexity_score += subqueries * 3

    # Count UNIONs
    unions = len(re.findall(r"\bUNION\b", query, re.IGNORECASE))
    complexity_score += unions * 2

    # Count aggregations
    aggregations = len(
        re.findall(
            r"\b(COUNT|SUM|AVG|MAX|MIN|GROUP_CONCAT)\b", query, re.IGNORECASE
        )
    )
    complexity_score += aggregations

    return {
        "complexity_score": complexity_score,
        "joins": joins,
        "subqueries": subqueries,
        "unions": unions,
        "aggregations": aggregations,
    }
