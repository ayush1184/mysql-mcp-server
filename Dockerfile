# MySQL MCP Server - Production Docker image
# Author: Ayush Singh
# https://hub.docker.com/r/ayush1184docker/mysql-mcp-server

FROM python:3.11-slim

# Prevent Python from writing pyc and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# OCI / Docker labels for Docker Hub and production
LABEL org.opencontainers.image.title="MySQL MCP Server" \
      org.opencontainers.image.description="MCP server for MySQL with Langchain integration" \
      org.opencontainers.image.vendor="Ayush Singh" \
      org.opencontainers.image.source="https://github.com/ayushsingh/mysql-mcp-server" \
      org.opencontainers.image.licenses="MIT" \
      maintainer="Ayush Singh"

WORKDIR /app

# Install dependencies first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/

# Run as non-root user for security (UID 10000 to avoid system-uid warning on slim)
RUN addgroup --system --gid 10000 mcp && \
    adduser --system --uid 10000 --gid 10000 --no-create-home mcp && \
    chown -R mcp:mcp /app

USER mcp

# MCP communicates over stdio; keep stdin open for Cursor/Claude
# Do not use -t (TTY) so stdio is clean for the MCP protocol
ENTRYPOINT ["python", "-m", "src.server"]
