"""Optional SQL agent wrapper for Langchain."""

from typing import Optional, Any
from langchain.agents import create_sql_agent
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from langchain.llms.base import BaseLLM
from langchain_community.utilities import SQLDatabase
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger("langchain.sql_agent")


def create_mysql_agent(
    llm: BaseLLM,
    database: Optional[str] = None,
    verbose: bool = False,
) -> Any:
    """Create a Langchain SQL agent for MySQL.

    Args:
        llm: Langchain LLM instance
        database: Optional database name
        verbose: Enable verbose output

    Returns:
        SQL agent instance
    """
    config = get_config()
    db_name = database or config.database or ""

    connection_string = (
        config.connection_string
        or f"mysql+pymysql://{config.user}:{config.password}@{config.host}:{config.port}/{db_name}"
    )

    db = SQLDatabase.from_uri(connection_string)
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)

    agent = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=verbose,
    )

    return agent
