"""Tool for creating use cases (AI use cases) in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.exceptions import ValidationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def create_use_case(
    client: WxGovClient,
    name: str,
    description: str,
    inventory_id: str,
    risk_level: str = "low",
    status: str = "development",
    owner: Optional[str] = None,
    tags: Optional[list[str]] = None,
    additional_details: Optional[dict[str, Any]] = None,
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    Create a new Use Case (AI Use Case) in watsonx.governance.
    
    A Use Case represents an AI use case that can track multiple model versions
    throughout their lifecycle.
    
    Args:
        client: WxGov HTTP client
        name: Name of the use case
        description: Detailed description of the AI use case
        inventory_id: Target inventory GUID where the use case will be created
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
            - result: Created use case details including asset_id
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        ValidationError: If input validation fails
        APIError: If API request fails
    
    Example:
        >>> result = await create_use_case(
        ...     client=client,
        ...     name="Customer Churn Prediction",
        ...     description="ML model to predict customer churn risk",
        ...     inventory_id="abc-123-def",
        ...     risk_level="medium",
        ...     tags=["churn", "classification"]
        ... )
        >>> print(result["result"]["asset_id"])
    """
    # Validate inputs
    if not name or not name.strip():
        raise ValidationError("Use case name cannot be empty", field="name")
    
    if not description or not description.strip():
        raise ValidationError("Use case description cannot be empty", field="description")
    
    if not inventory_id or not inventory_id.strip():
        raise ValidationError("Inventory ID cannot be empty", field="inventory_id")
    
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
    
    logger.info(f"Creating use case: {name} in inventory {inventory_id}")
    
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
            path="/v1/aigov/model_inventory/use_cases",
            params={"catalog_id": inventory_id},
            json=request_body,
            environment=environment,
            api_key=api_key
        )
        
        # Extract key information
        asset_id = response.get("metadata", {}).get("asset_id") or response.get("asset_id")
        created_at = response.get("metadata", {}).get("created_at") or response.get("created_at")
        
        result = {
            "success": True,
            "operation": "create_use_case",
            "result": {
                "asset_id": asset_id,
                "name": name,
                "description": description,
                "inventory_id": inventory_id,
                "risk_level": risk_level,
                "status": status,
                "created_at": created_at,
                "owner": owner,
                "tags": tags
            },
            "message": f"Successfully created use case '{name}' in inventory {inventory_id}",
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"Use case created successfully: {asset_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to create use case: {str(e)}")
        raise

# Made with Bob