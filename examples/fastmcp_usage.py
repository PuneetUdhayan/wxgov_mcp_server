"""
Example demonstrating FastMCP features in watsonx.governance MCP server.

This example shows how to use the modernized server with:
- Context injection
- Structured outputs
- Resource queries
- Progress reporting
"""

import asyncio
import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    """Demonstrate FastMCP features."""
    
    # Configure server parameters
    server_params = StdioServerParameters(
        command="python",
        args=["main.py"],
        env={
            "WXGOV_ENVIRONMENT": os.getenv("WXGOV_ENVIRONMENT", "production"),
            "WXGOV_PROD_API_KEY": os.getenv("WXGOV_PROD_API_KEY", ""),
        }
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()
            print("✅ Connected to watsonx.governance MCP server\n")
            
            # ================================================================
            # 1. Query Resources (NEW in v0.2.0)
            # ================================================================
            print("=" * 60)
            print("1. Querying Server Resources")
            print("=" * 60)
            
            # List available resources
            resources = await session.list_resources()
            print(f"\nAvailable resources: {len(resources.resources)}")
            for resource in resources.resources:
                print(f"  - {resource.uri}: {resource.name}")
            
            # Read environment configuration
            print("\n📋 Reading config://environments")
            from pydantic import AnyUrl
            env_config = await session.read_resource(AnyUrl("config://environments"))
            if env_config.contents:
                print(env_config.contents[0].text if hasattr(env_config.contents[0], 'text') else env_config.contents[0])
            
            # Read server status
            print("\n📊 Reading config://status")
            status = await session.read_resource(AnyUrl("config://status"))
            if status.contents:
                print(status.contents[0].text if hasattr(status.contents[0], 'text') else status.contents[0])
            
            # ================================================================
            # 2. List Tools with Structured Outputs
            # ================================================================
            print("\n" + "=" * 60)
            print("2. Available Tools (with structured outputs)")
            print("=" * 60)
            
            tools = await session.list_tools()
            print(f"\nTotal tools: {len(tools.tools)}")
            for tool in tools.tools:
                print(f"\n📦 {tool.name}")
                print(f"   {tool.description}")
                if hasattr(tool, 'outputSchema') and tool.outputSchema:
                    print(f"   ✨ Returns structured output")
            
            # ================================================================
            # 3. Call Tool with Structured Output (Example)
            # ================================================================
            print("\n" + "=" * 60)
            print("3. Example Tool Call (Structured Output)")
            print("=" * 60)
            
            # Note: This is a demonstration. Replace with actual values.
            print("\n⚠️  To run this example, you need:")
            print("   - Valid catalog_id")
            print("   - Proper API credentials")
            print("\nExample call structure:")
            print("""
result = await session.call_tool(
    "create_model_entry",
    arguments={
        "name": "Customer Churn Prediction",
        "description": "ML model to predict customer churn risk",
        "catalog_id": "your-catalog-id",
        "risk_level": "medium",
        "tags": ["churn", "classification"]
    }
)

# Access structured output
if result.structuredContent:
    print(f"Asset ID: {result.structuredContent['asset_id']}")
    print(f"Status: {result.structuredContent['status']}")
    print(f"Environment: {result.structuredContent['environment']}")
            """)
            
            # ================================================================
            # 4. Context Features
            # ================================================================
            print("\n" + "=" * 60)
            print("4. Context Features (Server-side)")
            print("=" * 60)
            
            print("""
The server now uses Context injection for:

✅ Automatic client access:
   wxgov_client = ctx.request_context.lifespan_context.wxgov_client

✅ Progress reporting:
   await ctx.info("Creating model entry...")
   await ctx.error("Failed to create entry")

✅ Logging with levels:
   await ctx.debug("Debug information")
   await ctx.warning("Warning message")

✅ Server metadata:
   server_name = ctx.fastmcp.name
   config = ctx.request_context.lifespan_context.config
            """)
            
            # ================================================================
            # 5. Lifespan Management
            # ================================================================
            print("\n" + "=" * 60)
            print("5. Lifespan Management")
            print("=" * 60)
            
            print("""
The server uses lifespan management for:

✅ Automatic initialization:
   - Configuration loading
   - IAM client setup
   - WxGov client initialization

✅ Automatic cleanup:
   - Close HTTP clients
   - Clear token cache
   - Release resources

✅ Type-safe context:
   @dataclass
   class AppContext:
       config: Config
       iam_client: IAMClient
       wxgov_client: WxGovClient
            """)
            
            print("\n" + "=" * 60)
            print("✅ Example completed!")
            print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
