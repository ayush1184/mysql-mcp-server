"""Example of using MySQL MCP Server with Langchain SQL Agent."""

from langchain.llms import OpenAI
from src.langchain.sql_agent import create_mysql_agent

# Initialize LLM
llm = OpenAI(temperature=0)

# Create MySQL SQL agent
agent = create_mysql_agent(
    llm=llm,
    database="your_database",
    verbose=True,
)

# Example: Natural language query
response = agent.run("How many users are in the database?")
print(response)

# Example: Complex query
response = agent.run("Find all orders from the last month with total amount greater than $100")
print(response)

# Example: Schema exploration
response = agent.run("What tables exist in the database and what are their structures?")
print(response)
