# Migration Guide: v0.1.0 → v0.2.0 (FastMCP)

This guide helps you migrate from the low-level Server implementation (v0.1.0) to the modern FastMCP implementation (v0.2.0).

## Overview

Version 0.2.0 represents a complete modernization of the codebase using FastMCP, the high-level framework from the MCP Python SDK. This brings significant improvements in code quality, maintainability, and developer experience.

## What Changed?

### Architecture Changes

#### Before (v0.1.0)
```python
from mcp.server import Server
from mcp.server.stdio import stdio_server

app = Server("wxgov-mcp-server")

# Global state
_config = None
_iam_client = None
_wxgov_client = None

def get_clients():
    global _config, _iam_client, _wxgov_client
    # Initialize clients...
    return _config, _iam_client, _wxgov_client

@app.tool()
async def create_model_entry(...) -> str:
    config, iam_client, wxgov_client = get_clients()
    # Tool implementation...
    return f"✅ {result['message']}"

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )
```

#### After (v0.2.0)
```python
from mcp.server.fastmcp import FastMCP, Context
from contextlib import asynccontextmanager

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    # Initialize on startup
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        yield AppContext(config, iam_client, wxgov_client)
    finally:
        # Cleanup on shutdown
        await iam_client.close()
        await wxgov_client.close()

mcp = FastMCP("watsonx.governance", lifespan=app_lifespan)

@mcp.tool()
async def create_model_entry(
    ...,
    ctx: Context[ServerSession, AppContext]
) -> ModelEntryResult:
    # Access clients from context
    wxgov_client = ctx.request_context.lifespan_context.wxgov_client
    
    # Log progress
    await ctx.info("Creating model entry")
    
    # Return structured output
    return ModelEntryResult(...)

if __name__ == "__main__":
    mcp.run()  # That's it!
```

### Key Differences

| Aspect | v0.1.0 (Old) | v0.2.0 (New) |
|--------|--------------|--------------|
| **Framework** | Low-level `Server` | High-level `FastMCP` |
| **State Management** | Global variables | Lifespan context manager |
| **Client Access** | `get_clients()` function | Context injection |
| **Tool Returns** | Formatted strings | Pydantic models |
| **Logging** | Direct logger calls | Context methods (`ctx.info()`) |
| **Entry Point** | Manual `stdio_server()` setup | `mcp.run()` |
| **Type Safety** | Partial | Full with `AppContext` |
| **Lines of Code** | ~256 lines | ~413 lines (but more features!) |

## Migration Steps

### Step 1: Update Dependencies

No changes needed - MCP SDK version remains the same:
```toml
dependencies = [
    "mcp>=1.22.0",
    # ... other deps
]
```

### Step 2: Create AppContext

Create `src/context.py`:
```python
from dataclasses import dataclass
from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import Config

@dataclass
class AppContext:
    """Application context with typed dependencies."""
    config: Config
    iam_client: IAMClient
    wxgov_client: WxGovClient
```

### Step 3: Create Pydantic Models

Create `src/models/` directory with response models:

```python
# src/models/model_entry.py
from pydantic import BaseModel, Field

class ModelEntryResult(BaseModel):
    """Structured output for model entry creation."""
    asset_id: str = Field(description="Created model entry asset ID")
    name: str = Field(description="Model entry name")
    # ... other fields
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")
```

### Step 4: Implement Lifespan Manager

In `src/server.py`:
```python
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    """Manage application lifecycle with type-safe context."""
    # Initialize on startup
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        yield AppContext(config, iam_client, wxgov_client)
    finally:
        # Cleanup on shutdown
        await iam_client.close()
        await wxgov_client.close()
```

### Step 5: Create FastMCP Server

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "watsonx.governance",
    instructions="MCP server for IBM watsonx.governance API...",
    lifespan=app_lifespan
)
```

### Step 6: Migrate Tools

**Before:**
```python
@app.tool()
async def create_model_entry(
    name: str,
    description: str,
    catalog_id: str,
    # ... other params
) -> str:
    config, iam_client, wxgov_client = get_clients()
    result = await create_model_entry_impl(...)
    return f"✅ {result['message']}\n\nDetails:\n{_format_result(result['result'])}"
```

**After:**
```python
@mcp.tool()
async def create_model_entry(
    name: str,
    description: str,
    catalog_id: str,
    ctx: Context[ServerSession, AppContext],  # NEW: Context parameter
    # ... other params
) -> ModelEntryResult:  # NEW: Structured return type
    # Access clients from context
    wxgov_client = ctx.request_context.lifespan_context.wxgov_client
    config = ctx.request_context.lifespan_context.config
    
    # Log progress
    await ctx.info(f"Creating model entry: {name}")
    
    # Call implementation
    result = await create_model_entry_impl(...)
    
    # Return structured output
    return ModelEntryResult(
        asset_id=result_data["asset_id"],
        name=result_data["name"],
        # ... other fields
        message=result["message"],
        environment=env
    )
```

### Step 7: Add Resources (Optional)

New feature in v0.2.0:
```python
@mcp.resource("config://status")
async def get_server_status(ctx: Context[ServerSession, AppContext]) -> str:
    """Get server status and health information."""
    config = ctx.request_context.lifespan_context.config
    return f"""# Server Status
- Status: ✅ Running
- Environment: {config.environment}
"""
```

### Step 8: Simplify Entry Point

**Before (`main.py`):**
```python
import asyncio
from src.server import main

if __name__ == "__main__":
    asyncio.run(main())
```

**After (`main.py`):**
```python
from src.server import mcp

if __name__ == "__main__":
    mcp.run()
```

## Benefits of Migration

### 1. Cleaner Code
- No global state management
- No manual client initialization
- Automatic cleanup on shutdown

### 2. Type Safety
- Typed `AppContext` dataclass
- Pydantic models for validation
- Full IDE support and autocomplete

### 3. Better Error Handling
- Automatic error formatting
- Context-aware logging
- Progress reporting built-in

### 4. Modern Patterns
- Lifespan management (like FastAPI)
- Dependency injection via Context
- Structured outputs with validation

### 5. Developer Experience
- Less boilerplate code
- Clearer separation of concerns
- Easier to test and maintain

## Breaking Changes

### For End Users
**None!** The tool interfaces remain exactly the same. All tools accept the same parameters and work identically from the client perspective.

### For Developers

1. **Tool Signatures**: Must add `ctx: Context[ServerSession, AppContext]` parameter
2. **Return Types**: Must return Pydantic models instead of strings
3. **Client Access**: Use `ctx.request_context.lifespan_context` instead of `get_clients()`
4. **Logging**: Use `await ctx.info()` instead of `logger.info()`

## Testing Your Migration

### 1. Run the Server
```bash
python main.py
```

### 2. Test with MCP Inspector
```bash
uv run mcp dev main.py
```

### 3. Verify Tools Work
All four tools should work identically:
- `create_model_entry`
- `create_external_model`
- `associate_workspaces_to_use_case`
- `track_model`

### 4. Check New Resources
Query the new resource endpoints:
- `config://environments`
- `config://status`

## Rollback Plan

If you need to rollback to v0.1.0:

```bash
git checkout v0.1.0
pip install -e .
```

The old implementation is preserved in git history.

## Getting Help

- **Issues**: Open an issue on GitHub
- **Questions**: Check the [FastMCP documentation](https://modelcontextprotocol.github.io/python-sdk/)
- **Examples**: See `src/server.py` for complete implementation

## Next Steps

After migration:
1. ✅ Test all tools thoroughly
2. ✅ Update any custom integrations
3. ✅ Review new resource endpoints
4. ✅ Consider adding more resources for your use case
5. ✅ Enjoy the cleaner, more maintainable codebase!

---

**Migration completed?** Update your version to v0.2.0 in `pyproject.toml`:
```toml
[project]
version = "0.2.0"