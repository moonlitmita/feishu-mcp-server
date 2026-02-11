#Copyright 2026-present Yu Wang. All Rights Reserved.
#
#Distributed under MIT license.
#See file LICENSE for detail or copy at https://opensource.org/licenses/MIT

"""
Feishu MCP Server - Model Context Protocol Server for sending messages to Feishu groups
This MCP server provides tools for sending messages to Feishu groups as requested by the AI assistant.
"""

import os
from typing import Dict, Any
import aiohttp

# 导入 FastMCP 和相关组件
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.server.fastmcp.server import Context
from logger_config import get_logger
from dotenv import load_dotenv

load_dotenv()

# Define the Feishu bot name from environment variable
FEISHU_BOT_NAME = os.getenv("FEISHU_BOT_NAME", "AI Assistant")
FEISHU_WEBHOOK_URL = os.getenv("FEISHU_WEBHOOK_URL", "").strip()

# 创建自定义传输安全设置，禁用 DNS 重绑定保护
transport_security_settings = TransportSecuritySettings(
    enable_dns_rebinding_protection=False
)

# Initialize FastMCP server with custom transport security settings
mcp = FastMCP(
    name="feishu-mcp-server",
    transport_security=transport_security_settings
)

logger = get_logger(__name__)

@mcp.tool(
    name="send_feishu_message",
    description="Send a message to a Feishu group using a webhook"
)
async def send_feishu_message(webhook_url: str = "", message: str = "", title: str = "AI Assistant Notification", message_type: str = "text", context: Context = None) -> Dict[str, Any]:
    """
    Send a message to a Feishu group using a webhook.

    Args:
        webhook_url: The Feishu webhook URL to send the message to (optional, defaults to environment variable)
        message: The text message to send
        title: Optional title for the message card
        message_type: Type of message ('text' or 'post')

    Returns:
        Dict containing success status and result
    """
    # Use environment variable as fallback if no webhook_url provided
    if not webhook_url:
        webhook_url = FEISHU_WEBHOOK_URL
        if not webhook_url:
            logger.error("No webhook URL provided and FEISHU_WEBHOOK_URL environment variable is not set")
            return {
                "success": False,
                "error": "No webhook URL provided and FEISHU_WEBHOOK_URL environment variable is not set"
            }

    # Check if message is empty
    if not message:
        logger.error("Message is required")
        return {
            "success": False,
            "error": "Message is required"
        }

    try:
        # Prepare the payload based on message type
        if message_type == "post":
            # For rich text posts
            payload = {
                "msg_type": "post",
                "content": {
                    "post": {
                        "zh_cn": {
                            "title": title,
                            "content": [
                                [
                                    {
                                        "tag": "text",
                                        "text": message
                                    }
                                ]
                            ]
                        }
                    }
                }
            }
        else:
            # For simple text messages
            payload = {
                "msg_type": "text",
                "content": {
                    "text": f"[{FEISHU_BOT_NAME}] {title}\n\n{message}"
                }
            }

        # Send the request to Feishu webhook
        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get("code") == 0:  # Feishu success code
                        logger.info(f"Successfully sent message to Feishu: {message[:50]}...")
                        return {
                            "success": True,
                            "message": "Message sent successfully to Feishu group",
                            "result": result
                        }
                    else:
                        logger.error(f"Feishu API returned error: {result}")
                        return {
                            "success": False,
                            "error": f"Feishu API returned error: {result}"
                        }
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to send message to Feishu: HTTP {response.status}, {error_text}")
                    return {
                        "success": False,
                        "error": f"HTTP {response.status}: {error_text}"
                    }
    except Exception as e:
        logger.error(f"Exception occurred while sending message to Feishu: {str(e)}")
        return {
            "success": False,
            "error": f"Exception occurred: {str(e)}"
        }


@mcp.tool(
    name="send_feishu_card_message",
    description="Send a rich card message to a Feishu group with title, content, and optional image"
)
async def send_feishu_card_message(webhook_url: str = "", title: str = "", content: str = "", image_url: str = "", author: str = "AI Assistant", context: Context = None) -> Dict[str, Any]:
    """
    Send a rich card message to a Feishu group.

    Args:
        webhook_url: The Feishu webhook URL to send the message to (optional, defaults to environment variable)
        title: Title of the card message
        content: Main content of the card message
        image_url: Optional image URL to include in the card
        author: Author/Source of the message

    Returns:
        Dict containing success status and result
    """
    # Use environment variable as fallback if no webhook_url provided
    if not webhook_url:
        webhook_url = FEISHU_WEBHOOK_URL
        if not webhook_url:
            logger.error("No webhook URL provided and FEISHU_WEBHOOK_URL environment variable is not set")
            return {
                "success": False,
                "error": "No webhook URL provided and FEISHU_WEBHOOK_URL environment variable is not set"
            }

    # Check if title and content are empty
    if not title:
        logger.error("Title is required")
        return {
            "success": False,
            "error": "Title is required"
        }

    if not content:
        logger.error("Content is required")
        return {
            "success": False,
            "error": "Content is required"
        }

    try:
        # Prepare the rich card message payload
        post_content = [
            [{"tag": "text", "text": content}]
        ]

        if image_url:
            post_content.append([
                {"tag": "img", "image_url": image_url}
            ])

        post_content.append([
            {"tag": "text", "text": f"\n— {author}"}
        ])

        payload = {
            "msg_type": "post",
            "content": {
                "post": {
                    "zh_cn": {
                        "title": title,
                        "content": post_content
                    }
                }
            }
        }

        # Send the request to Feishu webhook
        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get("code") == 0:  # Feishu success code
                        logger.info(f"Successfully sent card message to Feishu: {title}")
                        return {
                            "success": True,
                            "message": "Card message sent successfully to Feishu group",
                            "result": result
                        }
                    else:
                        logger.error(f"Feishu API returned error: {result}")
                        return {
                            "success": False,
                            "error": f"Feishu API returned error: {result}"
                        }
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to send card message to Feishu: HTTP {response.status}, {error_text}")
                    return {
                        "success": False,
                        "error": f"HTTP {response.status}: {error_text}"
                    }
    except Exception as e:
        logger.error(f"Exception occurred while sending card message to Feishu: {str(e)}")
        return {
            "success": False,
            "error": f"Exception occurred: {str(e)}"
        }


def run_server(transport="stdio"):
    """Run the Feishu MCP server with specified transport.
    Note: Only HTTP transports are recommended for production use."""
    if transport == "stdio":
        logger.warning("STDIO transport is deprecated. Use HTTP transport for production.")
        # Even though stdio is requested, we'll issue a warning and suggest using HTTP
        return
    else:
        logger.info(f"Feishu MCP Server started with {transport} transport and listening...")
        # The tools are automatically registered via the decorators
        mcp.run(transport=transport)


def run_http_server_with_config(port=3000, host="0.0.0.0"):
    """Run the Feishu MCP server with HTTP transport and custom configuration for better connection handling"""
    import uvicorn

    # Configure streamable HTTP settings for better connection management
    mcp.settings.streamable_http_path = "/mcp"

    # Get the ASGI application from the MCP server
    app = mcp.streamable_http_app()

    logger.info(f"Starting HTTP server with improved connection handling and security config on {host}:{port}")

    # Run the server with uvicorn, with configuration for better connection handling
    uvicorn.run(
        app,
        host=host,
        port=port,
        # Additional options for better connection handling
        timeout_keep_alive=30,  # Keep alive timeout in seconds
        timeout_graceful_shutdown=5,  # Graceful shutdown timeout
        log_level="info"
    )


if __name__ == "__main__":
    import sys

    transport = sys.argv[1] if len(sys.argv) > 1 else "streamable_http"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 3000  # Default port for HTTP transport

    if transport == "http" or transport == "streamable_http":
        # For HTTP/streamable_http transport, we need to run the server differently
        logger.info(f"Starting HTTP server with {transport} transport on port {port}")

        # Use the improved configuration for better connection handling
        run_http_server_with_config(port=port, host="0.0.0.0")
    elif transport == "stdio":
        # Warn about deprecated stdio mode
        logger.warning("STDIO transport is deprecated. Use HTTP transport for production.")
    else:
        logger.error(f"Unsupported transport: {transport}. Use 'http' or 'streamable_http'.")