"""Tool for creating model entries (AI use cases) in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.exceptions import ValidationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def create_model_entry(
    client: WxGovClient,
    name: str,
    description: str,
    catalog_id: str,
    risk_level: str = "low",
    status: str = "development",
    owner: Optional[str] = None,
    tags: Optional[list[str]] = None,
    additional_details: Optional[dict[str, Any]] = None,
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    Create a new Model Entry (AI Use Case) in watsonx.governance.
    
    A Model Entry represents an AI use case that can track multiple model versions
    throughout their lifecycle.
    
    Args:
        client: WxGov HTTP client
        name: Name of the model entry
        description: Detailed description of the AI use case
        catalog_id: Target catalog GUID where the model entry will be created
        risk_level: Risk level (low, medium, high). Defaults to "low"
        status: Current status (development, validation, production, retired). Defaults to "development"
        owner: Owner identifier (defaults to authenticated user)
        tags: Optional list of tags for categorization
        additional_details: Optional dictionary of additional metadata
        environment: Target environment (dev/staging/production)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating success
            - operation: Operation name
            - result: Created model entry details including asset_id
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        ValidationError: If input validation fails
        APIError: If API request fails
    
    Example:
        >>> result = await create_model_entry(
        ...     client=client,
        ...     name="Customer Churn Prediction",
        ...     description="ML model to predict customer churn risk",
        ...     catalog_id="abc-123-def",
        ...     risk_level="medium",
        ...     tags=["churn", "classification"]
        ... )
        >>> print(result["result"]["asset_id"])
    """
    # Validate inputs
    if not name or not name.strip():
        raise ValidationError("Model entry name cannot be empty", field="name")
    
    if not description or not description.strip():
        raise ValidationError("Model entry description cannot be empty", field="description")
    
    if not catalog_id or not catalog_id.strip():
        raise ValidationError("Catalog ID cannot be empty", field="catalog_id")
    
    # Validate risk_level
    valid_risk_levels = ["low", "medium", "high"]
    if risk_level.lower() not in valid_risk_levels:
        raise ValidationError(
            f"Invalid risk_level '{risk_level}'. Must be one of: {', '.join(valid_risk_levels)}",
            field="risk_level"
        )
    
    # Validate status
    valid_statuses = ["development", "validation", "production", "retired"]
    if status.lower() not in valid_statuses:
        raise ValidationError(
            f"Invalid status '{status}'. Must be one of: {', '.join(valid_statuses)}",
            field="status"
        )
    
    logger.info(f"Creating model entry: {name} in catalog {catalog_id}")
    
    # Prepare request body
    request_body: dict[str, Any] = {
        "name": name.strip(),
        "description": description.strip(),
        "risk_level": risk_level.lower(),
        "status": status.lower()
    }
    
    if owner:
        request_body["owner"] = owner
    
    if tags:
        request_body["tags"] = [tag.strip() for tag in tags if tag.strip()]
    
    if additional_details:
        request_body["additional_details"] = additional_details
    
    # Make API request
    try:
        response = await client.post(
            path="/v1/aigov/model_inventory/model_entries",
            params={"catalog_id": catalog_id},
            json=request_body,
            environment=environment,
            api_key=api_key
        )
        
        # Extract key information
        asset_id = response.get("metadata", {}).get("asset_id") or response.get("asset_id")
        created_at = response.get("metadata", {}).get("created_at") or response.get("created_at")
        
        result = {
            "success": True,
            "operation": "create_model_entry",
            "result": {
                "asset_id": asset_id,
                "name": name,
                "description": description,
                "catalog_id": catalog_id,
                "risk_level": risk_level,
                "status": status,
                "created_at": created_at,
                "owner": owner,
                "tags": tags
            },
            "message": f"Successfully created model entry '{name}' in catalog {catalog_id}",
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"Model entry created successfully: {asset_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to create model entry: {str(e)}")
        raise

# Made with Bob
