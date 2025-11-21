"""Main MCP server for watsonx.governance using FastMCP."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, Literal

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import get_config
from src.context import AppContext
from src.models import (
    ExternalModelResult,
    InventoryListResult,
    UseCaseResult,
    TrackingResult,
    WorkspaceAssociationResult,
)
from src.tools.external_model import create_external_model as create_external_model_impl
from src.tools.inventory import list_inventories as list_inventories_impl
from src.tools.use_case import create_use_case as create_use_case_impl
from src.tools.tracking import track_model as track_model_impl
from src.tools.workspace import associate_workspaces_to_use_case as associate_workspaces_impl
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    """
    Manage application lifecycle with type-safe context.
    
    Initializes clients on startup and ensures proper cleanup on shutdown.
    """
    logger.info("Starting watsonx.governance MCP server")
    
    # Initialize on startup
    config = get_config()
    logger.info(f"Configuration loaded for environment: {config.environment}")
    
    iam_client = IAMClient(config)
    logger.info("IAM client initialized")
    
    wxgov_client = WxGovClient(config, iam_client)
    logger.info("WxGov client initialized")
    
    try:
        yield AppContext(
            config=config,
            iam_client=iam_client,
            wxgov_client=wxgov_client
        )
    finally:
        # Cleanup on shutdown
        logger.info("Shutting down watsonx.governance MCP server")
        await iam_client.close()
        await wxgov_client.close()
        logger.info("Cleanup completed")


# Create FastMCP server with lifespan management
mcp = FastMCP(
    "watsonx.governance",
    instructions=(
        "MCP server for IBM watsonx.governance API. "
        "Manage AI model lifecycle, governance, and compliance tracking. "
        "Create use cases, register external models, associate workspaces, and track model versions."
    ),
    lifespan=app_lifespan
)


# ============================================================================
# TOOLS
# ============================================================================

@mcp.tool()
async def list_inventories(
    ctx: Context[ServerSession, AppContext],
    limit: int = 50,
    skip: int = 0,
    name: str | None = None,
    environment: Literal["dev", "staging", "production"] | None = None,
    api_key: str | None = None
) -> InventoryListResult:
    """
    List all inventories (categories) in watsonx.governance.
    
    Inventories are containers that organize AI assets and use cases.
    They were previously called "catalogs" but are now referred to as "inventories".
    
    Args:
        ctx: Context with access to clients and logging (auto-injected)
        limit: Maximum number of inventories to return (default: 50)
        skip: Number of inventories to skip for pagination (default: 0)
        name: Optional filter by inventory name
        environment: Target environment (dev/staging/production, optional)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        InventoryListResult with list of inventories
    """
    await ctx.info(f"Listing inventories (limit: {limit}, skip: {skip})")
    
    try:
        # Get client from context
        wxgov_client = ctx.request_context.lifespan_context.wxgov_client
        config = ctx.request_context.lifespan_context.config
        
        # Call implementation
        result = await list_inventories_impl(
            wxgov_client, limit, skip, name, environment, api_key
        )
        
        # Extract data for structured output
        result_data = result["result"]
        env = environment or config.environment
        
        await ctx.info(f"Retrieved {len(result_data['inventories'])} inventories")
        
        return InventoryListResult(
            inventories=result_data["inventories"],
            total_count=result_data["total_count"],
            message=result["message"],
            environment=env
        )
    except Exception as e:
        await ctx.error(f"Failed to list inventories: {str(e)}")
        raise


@mcp.tool()
async def create_use_case(
    name: str,
    description: str,
    inventory_id: str,
    ctx: Context[ServerSession, AppContext],
    risk_level: Literal["low", "medium", "high"] = "low",
    status: Literal["development", "validation", "production", "retired"] = "development",
    owner: str | None = None,
    tags: list[str] | None = None,
    environment: Literal["dev", "staging", "production"] | None = None,
    api_key: str | None = None
) -> UseCaseResult:
    """
    Create a new Use Case (AI Use Case) in watsonx.governance.
    
    A Use Case represents an AI use case that can track multiple model versions
    throughout their lifecycle.
    
    Args:
        name: Name of the use case
        description: Detailed description of the AI use case
        inventory_id: Target inventory GUID where the use case will be created
        ctx: Context with access to clients and logging (auto-injected)
        risk_level: Risk level (low, medium, high). Defaults to "low"
        status: Current status (development, validation, production, retired). Defaults to "development"
        owner: Owner identifier (optional, defaults to authenticated user)
        tags: Optional list of tags for categorization
        environment: Target environment (dev/staging/production, optional)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        UseCaseResult with created use case details
    """
    await ctx.info(f"Creating use case: {name}")
    
    try:
        # Get client from context
        wxgov_client = ctx.request_context.lifespan_context.wxgov_client
        config = ctx.request_context.lifespan_context.config
        
        # Call implementation
        result = await create_use_case_impl(
            wxgov_client, name, description, inventory_id,
            risk_level, status, owner, tags, None, environment, api_key
        )
        
        # Extract data for structured output
        result_data = result["result"]
        env = environment or config.environment
        
        await ctx.info(f"Use case created successfully: {result_data.get('asset_id')}")
        
        return UseCaseResult(
            asset_id=result_data["asset_id"],
            name=result_data["name"],
            description=result_data["description"],
            inventory_id=result_data["inventory_id"],
            risk_level=result_data["risk_level"],
            status=result_data["status"],
            created_at=result_data.get("created_at"),
            owner=result_data.get("owner"),
            tags=result_data.get("tags"),
            message=result["message"],
            environment=env
        )
    except Exception as e:
        await ctx.error(f"Failed to create use case: {str(e)}")
        raise


@mcp.tool()
async def create_external_model(
    name: str,
    description: str,
    inventory_id: str,
    model_type: str,
    external_model_provider: str,
    ctx: Context[ServerSession, AppContext],
    input_type: str | None = None,
    algorithm: str | None = None,
    deployment_details: dict[str, Any] | None = None,
    tags: list[str] | None = None,
    environment: Literal["dev", "staging", "production"] | None = None,
    api_key: str | None = None
) -> ExternalModelResult:
    """
    Create an external model (Model Stub) in watsonx.governance.
    
    External models are AI models managed outside of watsonx.ai but tracked
    in watsonx.governance for compliance and governance purposes.
    
    Args:
        name: Model name
        description: Model description
        inventory_id: Target inventory GUID
        model_type: Type of model (e.g., 'classification', 'regression', 'clustering')
        external_model_provider: Provider name (e.g., 'AWS SageMaker', 'Azure ML', 'Custom')
        ctx: Context with access to clients and logging (auto-injected)
        input_type: Input data type (e.g., 'structured', 'unstructured', 'text', 'image', optional)
        algorithm: Algorithm used (e.g., 'random_forest', 'neural_network', 'xgboost', optional)
        deployment_details: Optional deployment information (endpoint URL, version, etc.)
        tags: Optional list of tags for categorization
        environment: Target environment (dev/staging/production, optional)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        ExternalModelResult with created external model details
    """
    await ctx.info(f"Creating external model: {name}")
    
    try:
        # Get client from context
        wxgov_client = ctx.request_context.lifespan_context.wxgov_client
        config = ctx.request_context.lifespan_context.config
        
        # Call implementation
        result = await create_external_model_impl(
            wxgov_client, name, description, inventory_id,
            model_type, external_model_provider, input_type,
            algorithm, deployment_details, None, None, tags, environment, api_key
        )
        
        # Extract data for structured output
        result_data = result["result"]
        env = environment or config.environment
        
        await ctx.info(f"External model created successfully: {result_data.get('asset_id')}")
        
        return ExternalModelResult(
            asset_id=result_data["asset_id"],
            name=result_data["name"],
            description=result_data["description"],
            inventory_id=result_data["inventory_id"],
            model_type=result_data["model_type"],
            external_model_provider=result_data["external_model_provider"],
            algorithm=result_data.get("algorithm"),
            input_type=input_type,
            deployment_details=deployment_details,
            created_at=result_data.get("created_at"),
            tags=result_data.get("tags"),
            message=result["message"],
            environment=env
        )
    except Exception as e:
        await ctx.error(f"Failed to create external model: {str(e)}")
        raise


@mcp.tool()
async def associate_workspaces_to_use_case(
    ai_usecase_id: str,
    inventory_id: str,
    workspaces: list[dict[str, str]],
    ctx: Context[ServerSession, AppContext],
    phase_name: Literal["Develop", "Validate", "Operate"] = "Develop",
    environment: Literal["dev", "staging", "production"] | None = None,
    api_key: str | None = None
) -> WorkspaceAssociationResult:
    """
    Associate workspaces (projects/spaces) with an AI use case.
    
    Links different environments where models are developed, validated, and deployed
    to an AI use case for lifecycle tracking.
    
    Args:
        ai_usecase_id: Model Entry Asset GUID (AI use case ID)
        inventory_id: Catalog GUID where the AI use case resides
        workspaces: List of workspaces to associate. Each workspace must have:
            - id: Workspace GUID
            - type: Either "project" or "space"
            - name: Workspace name
        ctx: Context with access to clients and logging (auto-injected)
        phase_name: Lifecycle phase (Develop, Validate, Operate). Defaults to "Develop"
        environment: Target environment (dev/staging/production, optional)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        WorkspaceAssociationResult with association details
    """
    await ctx.info(f"Associating {len(workspaces)} workspace(s) to use case {ai_usecase_id}")
    
    try:
        # Get client from context
        wxgov_client = ctx.request_context.lifespan_context.wxgov_client
        config = ctx.request_context.lifespan_context.config
        
        # Call implementation
        result = await associate_workspaces_impl(
            wxgov_client, ai_usecase_id, inventory_id,
            workspaces, phase_name, environment, api_key
        )
        
        env = environment or config.environment
        
        await ctx.info(f"Workspaces associated successfully")
        
        return WorkspaceAssociationResult(
            ai_usecase_id=ai_usecase_id,
            inventory_id=inventory_id,
            phase_name=phase_name,
            workspaces_count=len(workspaces),
            workspaces=workspaces,
            message=result["message"],
            environment=env
        )
    except Exception as e:
        await ctx.error(f"Failed to associate workspaces: {str(e)}")
        raise


@mcp.tool()
async def track_model(
    inventory_id: str,
    asset_id: str,
    usecase_inventory_id: str,
    usecase_id: str,
    version_number: str,
    approach_id: str,
    ctx: Context[ServerSession, AppContext],
    phase: Literal["Develop", "Validate", "Operate"] = "Develop",
    owner: str | None = None,
    environment: Literal["dev", "staging", "production"] | None = None,
    api_key: str | None = None
) -> TrackingResult:
    """
    Track an external model to an AI use case.
    
    Creates a link for lifecycle tracking and governance across different phases,
    connecting a model asset to its parent AI use case.
    
    Args:
        inventory_id: Inventory ID where the model asset resides
        asset_id: Model asset ID to track
        usecase_inventory_id: Inventory ID where the AI use case resides
        usecase_id: AI use case ID to link the model to
        version_number: Version number for this model instance
        approach_id: Approach ID for versioning and tracking
        ctx: Context with access to clients and logging (auto-injected)
        phase: Lifecycle phase (Develop, Validate, Operate). Defaults to "Develop"
        owner: Owner identifier (optional)
        environment: Target environment (dev/staging/production, optional)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        TrackingResult with model tracking details
    """
    await ctx.info(f"Tracking model {asset_id} to use case {usecase_id}")
    
    try:
        # Get client from context
        wxgov_client = ctx.request_context.lifespan_context.wxgov_client
        config = ctx.request_context.lifespan_context.config
        
        # Call implementation
        result = await track_model_impl(
            wxgov_client, inventory_id, asset_id,
            usecase_inventory_id, usecase_id, version_number,
            approach_id, phase, owner, None, environment, api_key
        )
        
        env = environment or config.environment
        
        await ctx.info(f"Model tracked successfully")
        
        return TrackingResult(
            inventory_id=inventory_id,
            asset_id=asset_id,
            usecase_id=usecase_id,
            version_number=version_number,
            approach_id=approach_id,
            phase=phase,
            owner=owner,
            message=result["message"],
            environment=env
        )
    except Exception as e:
        await ctx.error(f"Failed to track model: {str(e)}")
        raise


# ============================================================================
# RESOURCES
# ============================================================================

@mcp.resource("config://environments")
def get_environments(ctx: Context[ServerSession, AppContext]) -> str:
    """Get available environments configuration."""
    config = ctx.request_context.lifespan_context.config
    
    return f"""# watsonx.governance Environments

## Current Environment
- **Name**: {config.environment}
- **API URL**: {config.api_url}
- **IAM URL**: {config.iam_url}

## Configuration
- **Request Timeout**: {config.request_timeout_seconds}s
- **Max Retries**: {config.max_retries}
- **Token Refresh Buffer**: {config.token_refresh_buffer_seconds}s

## Available Environments
Check config/environments.yaml for all configured environments.
"""


@mcp.resource("config://status")
async def get_server_status(ctx: Context[ServerSession, AppContext]) -> str:
    """Get server status and health information."""
    config = ctx.request_context.lifespan_context.config
    iam_client = ctx.request_context.lifespan_context.iam_client
    
    # Check if we can get a token (validates authentication)
    try:
        token = await iam_client.get_access_token()
        auth_status = "✅ Authenticated"
    except Exception as e:
        auth_status = f"❌ Authentication failed: {str(e)}"
    
    return f"""# Server Status

## General
- **Status**: ✅ Running
- **Server**: {ctx.fastmcp.name}
- **Environment**: {config.environment}

## Authentication
- **Status**: {auth_status}
- **IAM URL**: {config.iam_url}

## API
- **Base URL**: {config.api_url}
- **Timeout**: {config.request_timeout_seconds}s
- **Max Retries**: {config.max_retries}

## Tools Available
- list_inventories
- create_use_case
- create_external_model
- associate_workspaces_to_use_case
- track_model
"""

# Made with Bob
