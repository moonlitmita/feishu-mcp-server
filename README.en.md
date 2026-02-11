# Feishu MCP Server

Feishu MCP Server is a Model Context Protocol (MCP) server that allows AI assistants to call Feishu-related tools and send specified information to Feishu groups.

## Overview

The server provides the following features:
- Send simple text messages to Feishu groups
- Send rich text card messages to Feishu groups
- Integration with Feishu Open Platform via webhooks
- Support for HTTP and Streamable HTTP transport modes (recommended for production environments)
- The stdio transport mode has been deprecated; Streamable HTTP mode is recommended for containerized deployments

## Features

- **MCP Compatible**: Compatible with Model Context Protocol, integrable with AI assistants that support MCP
- **Asynchronous Processing**: Uses asynchronous HTTP requests for improved performance
- **Flexible Configuration**: Supports environment variable configuration
- **Error Handling**: Comprehensive error handling and logging

## Requirements

- Python 3.13+
- uv package manager (or pip)

## Installation

### Using uv (Recommended)

```bash
# Install dependencies
uv sync

# Or install runtime dependencies only
uv pip install -e .
```

### Using pip

```bash
# Install dependencies
pip install -e .
```

## Configuration

Before using the server, configure the following environment variables:

```bash
# Feishu group robot Webhook URL (Required)
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-url

# Robot name (Optional, defaults to "AI Assistant")
FEISHU_BOT_NAME=AI Assistant
```

### How to get Feishu group robot Webhook URL

1. Add a custom robot to the Feishu group
   - Open the Feishu group chat
   - Click the group settings in the upper right corner
   - Select "Group Bot"
   - Click "+ Add Bot"
   - Choose "Custom Bot"
   - Set the bot name and avatar
   - Select "Access via Webhook"
   - Copy the Webhook URL

## Usage

### 1. Start the MCP Server

```bash
# HTTP transport mode (recommended for containerized deployment)
python -m feishu_mcp_server http 3000

# Streamable HTTP transport mode (recommended for MCP client integration, especially for production environments)
python -m feishu_mcp_server streamable_http 3000

# By default, if no transport mode is specified, streamable_http will be used
python -m feishu_mcp_server
```

### 2. Integrate with MCP Client

Add the following configuration to your MCP configuration file:

#### HTTP Transport Mode (Production Environment/Containerized Deployment)

```json
{
  "mcpServers": {
    "feishu-mcp-server": {
      "command": "python",
      "args": [
        "-m",
        "feishu_mcp_server",
        "http",
        "3000"
      ],
      "transport": "http",
      "url": "http://localhost:3000/mcp",
      "disabled": false
    }
  }
}
```

#### Streamable HTTP Transport Mode (Recommended for MCP Client Integration, Especially Production Environments)

```json
{
  "mcpServers": {
    "feishu-mcp-server": {
      "command": "python",
      "args": [
        "-m",
        "feishu_mcp_server",
        "streamable_http",
        "3000"
      ],
      "transport": "streamable_http",
      "url": "http://localhost:3000/mcp",
      "disabled": false
    }
  }
}
```

### 3. Available Tools

#### send_feishu_message

Send a message to a Feishu group

Parameters:
- `webhook_url` (string, optional): Feishu webhook URL (optional, uses environment variable if not provided)
- `message` (string, required): Text message to send
- `title` (string, optional): Title of the message card (default: "AI Assistant Notification")
- `message_type` (string, optional): Message type ('text' or 'post') (default: 'text')

Example:
```json
{
  "name": "send_feishu_message",
  "arguments": {
    "message": "This is a test message from the AI assistant",
    "title": "System Notification"
  }
}
```

#### send_feishu_card_message

Send a rich text card message to a Feishu group

Parameters:
- `webhook_url` (string, optional): Feishu webhook URL (optional, uses environment variable if not provided)
- `title` (string, required): Title of the card message
- `content` (string, required): Main content of the card message
- `image_url` (string, optional): Image URL to include in the card
- `author` (string, optional): Message author/source (default: "AI Assistant")

Example:
```json
{
  "name": "send_feishu_card_message",
  "arguments": {
    "title": "Important Notice",
    "content": "This is the content of an important notice",
    "author": "System Notification"
  }
}
```

## Examples

### Send Simple Text Message

```json
{
  "name": "send_feishu_message",
  "arguments": {
    "message": "Good morning! This is a greeting message",
    "title": "Greeting"
  }
}
```

### Send Rich Text Card Message

```json
{
  "name": "send_feishu_card_message",
  "arguments": {
    "title": "Project Update",
    "content": "Project v1.0 has been released, including the following new features:\n- Feature A\n- Feature B\n- Feature C",
    "author": "System Bot"
  }
}
```

## Development

### Run Tests

```bash
python test_feishu_mcp.py
```

### Project Structure

```
feishu_mcp_server/
├── feishu_mcp_server.py   # Main server implementation
├── logger_config.py       # Logging configuration
├── README.md             # Project documentation
├── pyproject.toml        # Project configuration
└── .env                  # Environment variable configuration (local)
```

## Dependencies

- aiohttp: For asynchronous HTTP requests
- httpx: HTTP client library
- mcp: Model Context Protocol support
- python-dotenv: Environment variable loading

## Troubleshooting

### Common Issues

1. **Unable to send messages**
   - Check if `FEISHU_WEBHOOK_URL` is correctly configured
   - Confirm the robot is still in the group
   - Check network connection

2. **Environment variables not taking effect**
   - Confirm `.env` file format is correct
   - Check spelling of environment variable names

3. **Server won't start**
   - Confirm Python version meets requirements
   - Check if dependencies are properly installed

## Deploying in k3s/Kubernetes

Feishu MCP Server can be deployed in k3s or Kubernetes environments, with Streamable_HTTP transport mode recommended:

### Deployment Notes

1. **Transport Mode**: In k3s/Kubernetes environments, HTTP or Streamable HTTP transport modes must be used (stdio mode has been deprecated)
2. **Security**: Use Kubernetes Secrets to store sensitive information such as webhook URLs
3. **Service Exposure**: Expose the service to other components via Service
4. **Health Checks**: Configure appropriate health check probes
5. **Resource Limits**: Set appropriate resource requests and limits

## License

MIT