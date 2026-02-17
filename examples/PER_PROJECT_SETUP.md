# Per-Project Database Configuration in Cursor

This guide shows how to configure the MySQL MCP Server to use different databases for different Cursor projects.

## Overview

When working with multiple projects, each with its own MySQL database, you can use **project-scoped MCP configuration**. Each project gets its own `.cursor/mcp.json` file that points to that project's `.env` file containing database credentials.

## Setup Steps

1. **Create `.env` in each project** with that project's MySQL credentials:
   ```bash
   MYSQL_HOST=127.0.0.1
   MYSQL_PORT=3306
   MYSQL_USER=project_user
   MYSQL_PASSWORD=project_password
   MYSQL_DATABASE=project_database
   ```

2. **Create `.cursor/mcp.json` in each project** using one of the methods below.

## Method 1: Using Docker (Recommended)

Use this if you want to run the MCP server in Docker. Replace `/absolute/path/to/your/project/.env` with the actual absolute path to your project's `.env` file.

**Example for Project A** (`/Users/you/projectA/.cursor/mcp.json`):
```json
{
  "mcpServers": {
    "mysql": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "--env-file",
        "/Users/you/projectA/.env",
        "mysql-mcp-server:latest"
      ]
    }
  }
}
```

**Example for Project B** (`/Users/you/projectB/.cursor/mcp.json`):
```json
{
  "mcpServers": {
    "mysql": {
      "command": "docker",
      "args": [
        "run",
        "--rm",
        "-i",
        "--env-file",
        "/Users/you/projectB/.env",
        "mysql-mcp-server:latest"
      ]
    }
  }
}
```

**Prerequisites:**
- Build the Docker image once: `docker build -t mysql-mcp-server:latest /path/to/MySQL-MCP-Server`
- Each project's `.cursor/mcp.json` uses an absolute path to that project's `.env`

## Method 2: Using Local Python

Use this if you want to run the MCP server directly with Python. This method uses the `MYSQL_ENV_FILE` environment variable.

**If Cursor sets working directory to project root** (try this first):

**Example** (`.cursor/mcp.json` in your project):
```json
{
  "mcpServers": {
    "mysql": {
      "command": "python",
      "args": ["-m", "src.server"],
      "env": {
        "MYSQL_ENV_FILE": ".env"
      }
    }
  }
}
```

**If Cursor doesn't set working directory to project root**, use absolute path:

**Example for Project A** (`/Users/you/projectA/.cursor/mcp.json`):
```json
{
  "mcpServers": {
    "mysql": {
      "command": "python",
      "args": ["-m", "src.server"],
      "env": {
        "MYSQL_ENV_FILE": "/Users/you/projectA/.env"
      }
    }
  }
}
```

**Prerequisites:**
- MySQL MCP Server must be installed (globally or in a virtual environment accessible from your project)
- The `python` command must be able to import `src.server` (either install the package or ensure the MySQL MCP Server directory is in PYTHONPATH)

## How It Works

1. When you open **Project A** in Cursor:
   - Cursor reads `.cursor/mcp.json` from Project A's root
   - The MCP server loads Project A's `.env` file
   - All database operations use Project A's database credentials

2. When you switch to **Project B**:
   - Cursor reads `.cursor/mcp.json` from Project B's root
   - The MCP server loads Project B's `.env` file
   - All database operations use Project B's database credentials

## Example Files

- `cursor-workspace-env.json` - Example using `MYSQL_ENV_FILE` with local Python
- `cursor-docker.json` - Example using Docker with `--env-file`

## Troubleshooting

- **"Module not found" errors**: Ensure the MySQL MCP Server is installed or accessible
- **"File not found" errors**: Check that the `.env` path in your config is correct (use absolute paths if relative paths don't work)
- **Wrong database**: Verify that each project's `.env` file has the correct credentials for that project's database
