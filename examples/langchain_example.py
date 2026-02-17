"""Example of using MySQL MCP Server with Langchain."""

from langchain.agents import initialize_agent, AgentType
from langchain.llms import OpenAI
from src.langchain.adapters import create_langchain_tools

# Initialize LLM
llm = OpenAI(temperature=0)

# Get MySQL tools from MCP server
mysql_tools = create_langchain_tools()

# Create agent with MySQL tools
agent = initialize_agent(
    tools=mysql_tools,
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)

# Example: Query database
response = agent.run("List all tables in the database")
print(response)

# Example: Execute a query
response = agent.run("Select all users from the users table where age > 25")
print(response)

# Example: Get table schema
response = agent.run("Describe the users table structure")
print(response)
