# Dockerfile for Feishu MCP Server
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create a non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port for HTTP transport
EXPOSE 3000

# Run the server with streamable HTTP transport for better compatibility with K8s
CMD ["python", "-m", "feishu_mcp_server", "streamable_http", "3000"]