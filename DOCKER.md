# Docker & Docker Hub

**Author:** Ayush Singh

This document describes how to build, run, and publish the MySQL MCP Server Docker image.

## Pull from Docker Hub

If the image is published under `ayushsingh/mysql-mcp-server`:

```bash
docker pull ayushsingh/mysql-mcp-server:latest
```

Run with your own `.env` (use absolute path):

```bash
docker run --rm -i --env-file /path/to/your/.env ayushsingh/mysql-mcp-server:latest
```

Or pass environment variables directly:

```bash
docker run --rm -i \
  -e MYSQL_HOST=host.docker.internal \
  -e MYSQL_PORT=3306 \
  -e MYSQL_USER=root \
  -e MYSQL_PASSWORD=your_password \
  -e MYSQL_DATABASE=your_database \
  ayushsingh/mysql-mcp-server:latest
```

## Build locally

```bash
docker build -t ayushsingh/mysql-mcp-server:latest .
```

Or with version tag:

```bash
docker build -t ayushsingh/mysql-mcp-server:1.0.0 .
```

## Push to Docker Hub

1. **Create a Docker Hub account** at [hub.docker.com](https://hub.docker.com) and create a repository named `mysql-mcp-server`.

2. **Log in:**

   ```bash
   docker login
   ```

3. **Tag the image** (if you built with a different tag):

   ```bash
   docker tag mysql-mcp-server:latest ayushsingh/mysql-mcp-server:latest
   docker tag mysql-mcp-server:latest ayushsingh/mysql-mcp-server:1.0.0
   ```

4. **Push:**

   ```bash
   docker push ayushsingh/mysql-mcp-server:latest
   docker push ayushsingh/mysql-mcp-server:1.0.0
   ```

Replace `ayushsingh` with your Docker Hub username if different.

## Use with Cursor (Docker Hub image)

In your project's `.cursor/mcp.json`:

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
        "ayushsingh/mysql-mcp-server:latest"
      ]
    }
  }
}
```

Use the absolute path to your project's `.env` file. If MySQL runs on your host, set `MYSQL_HOST=host.docker.internal` in that `.env`.

## Compose

From the project root:

```bash
# Optional: start MySQL
docker compose up -d mysql

# Run the MCP server (ensure .env is configured)
docker compose run --rm mysql-mcp-server
```

The compose file uses the image name `ayushsingh/mysql-mcp-server:latest` so that after pushing to Docker Hub you can use `docker compose pull` and `docker compose run --rm mysql-mcp-server` without building.
