# Quick Start Guide

## Installation

1. **Clone or download this repository**

```bash
cd "MySQL MCP Server"
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure your MySQL connection**

Copy `.env.example` to `.env` and update with your MySQL credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```bash
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database
```

## Running the Server

### Standalone

```bash
python -m src.server
```

### With Claude Desktop

1. Open Claude Desktop configuration file:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

2. Add the MySQL MCP server configuration (see `examples/claude_desktop.json`)

3. Restart Claude Desktop

### With Claude Code

1. Configure MCP servers in Claude Code settings
2. Add MySQL server configuration (see `examples/claude_code.json`)

### With Cursor

1. Configure MCP servers in Cursor settings
2. Add MySQL server configuration (see `examples/cursor.json`)

#### Per-Project Database Configuration

You can use different MySQL databases for different projects by using **project-scoped MCP configuration**. Each project can have its own `.cursor/mcp.json` that points to that project's `.env` file.

**Option 1: Using Docker (Recommended)**

1. Create `.cursor/mcp.json` in your project root:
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
        "/absolute/path/to/your/project/.env",
        "mysql-mcp-server:latest"
      ]
    }
  }
}
```

Replace `/absolute/path/to/your/project/.env` with the absolute path to your project's `.env` file (e.g., `/Users/you/projectA/.env`). The image `ayush1184docker/mysql-mcp-server:latest` is available on [Docker Hub](https://hub.docker.com/r/ayush1184docker/mysql-mcp-server).

2. Use the image from Docker Hub or build locally:
```bash
# From Docker Hub (recommended):
docker pull ayush1184docker/mysql-mcp-server:latest

# Or build locally:
docker build -t ayush1184docker/mysql-mcp-server:latest /path/to/MySQL-MCP-Server
```

3. **If MySQL runs on your host machine** (not in Docker), set in your project's `.env`:
   ```bash
   MYSQL_HOST=host.docker.internal
   ```
   Otherwise the container would try to connect to `localhost` inside the container and fail.

**Option 2: Using Local Python**

1. Create `.cursor/mcp.json` in your project root:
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

If Cursor doesn't set the working directory to your project root, use an absolute path:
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

2. Ensure the MySQL MCP Server is installed (globally or in a virtual environment accessible from your project).

**How It Works**

- When you open project A in Cursor, Cursor reads `.cursor/mcp.json` from project A's root
- The MCP server loads the `.env` file specified (either via `--env-file` for Docker or `MYSQL_ENV_FILE` for local Python)
- Project A's database credentials are used automatically
- When you switch to project B, Cursor uses project B's `.cursor/mcp.json` and `.env`, connecting to project B's database

See `examples/cursor-workspace-env.json` for a complete example.

### With Docker

You can build and run the server in Docker so you don't need Python or dependencies installed locally.

1. **Build the image or pull from Docker Hub**

```bash
# Pull from Docker Hub (recommended):
docker pull ayush1184docker/mysql-mcp-server:latest

# Or build locally:
docker build -t ayush1184docker/mysql-mcp-server:latest .
```

Or with Compose:

```bash
docker compose build
```

2. **Create `.env`** with your MySQL credentials (see above). Use the same `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` as your MySQL container.
   - **MySQL in this compose**: set `MYSQL_HOST=mysql` and `MYSQL_PORT=3306`.
   - **MySQL in another project**: set `MYSQL_HOST=host.docker.internal` and the port your MySQL exposes (e.g. `3306` or `3367`).

3. **Run MySQL (in this project)**  
   If you use the MySQL service in this compose (zootopia-style):

```bash
docker compose up -d mysql
```

   Wait for MySQL to be healthy, then run the MCP server (it will connect to the `mysql` service by default):

```bash
docker compose run --rm mysql-mcp-server
```

   **If MySQL runs in another project** (e.g. another folder): set `MYSQL_HOST=host.docker.internal` in `.env` and use the same port your MySQL exposes. Then:

```bash
docker compose run --rm mysql-mcp-server
```

   Or run the image directly:

```bash
docker run --rm -i --env-file .env ayush1184docker/mysql-mcp-server:latest
```

4. **Use with Cursor via Docker**

- Pull the image once: `docker pull ayush1184docker/mysql-mcp-server:latest` (or build locally).
- In Cursor MCP settings, use the Docker-based config from `examples/cursor-docker.json`.
- Set `--env-file` to the **absolute path** to your `.env` (e.g. `/Users/you/MySQL MCP Server/.env`).

If MySQL runs on your host machine, the container can reach it at `host.docker.internal` (macOS/Windows). Set `MYSQL_HOST=host.docker.internal` in your `.env` when using Docker.

**Optional: run MySQL in Docker too**

```bash
# Start MySQL only
docker compose up -d mysql

# Point MCP at the container: in .env set MYSQL_HOST=mysql, then:
docker compose run --rm mysql-mcp-server
```

## Testing the Connection

Once configured, you can test by asking Claude:

- "List all databases"
- "Show tables in my database"
- "Describe the users table"
- "Select all users from the users table"

## Security Notes

- **Read-only mode**: Set `MYSQL_READ_ONLY=true` to prevent write operations
- **DDL restrictions**: Set `MYSQL_ALLOW_DDL=false` to prevent schema changes
- **DELETE restrictions**: Set `MYSQL_ALLOW_DELETE=false` to prevent deletions

## Troubleshooting

### Connection Errors

- Verify MySQL is running: `mysql -u root -p`
- Check firewall settings
- Verify credentials in `.env` file

### Permission Errors

- Ensure MySQL user has appropriate permissions
- Check `MYSQL_READ_ONLY`, `MYSQL_ALLOW_DDL`, `MYSQL_ALLOW_DELETE` settings

### Import Errors

- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.10+)

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [examples/](examples/) for configuration examples
- Explore available tools in the documentation
