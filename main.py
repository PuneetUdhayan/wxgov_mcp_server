"""Entry point for watsonx.governance MCP server."""

from src.server import mcp

if __name__ == "__main__":
    # FastMCP handles everything automatically
    # No need for asyncio.run() or manual initialization
    mcp.run()

# Made with Bob
