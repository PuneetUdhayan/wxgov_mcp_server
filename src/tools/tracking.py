"""Tool for tracking models to AI use cases in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.exceptions import ValidationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def track_model(
    client: WxGovClient,
    inventory_id: str,
    asset_id: str,
    usecase_inventory_id: str,
    usecase_id: str,
    version_number: str,
    approach_id: str,
    phase: str = "Develop",
    owner: Optional[str] = None,
    additional_metadata: Optional[dict[str, Any]] = None,
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    Track an external model to an AI use case.
    
    This creates a link between an external model asset and an AI use case,
    enabling lifecycle tracking and governance across different phases.
    
    Args:
        client: WxGov HTTP client
        inventory_id: Inventory ID where the model asset resides
        asset_id: Model asset ID to track
        usecase_inventory_id: Inventory ID where the AI use case resides
        usecase_id: AI use case ID to link the model to
        version_number: Version number for this model instance
        approach_id: Approach ID for versioning and tracking
        phase: Lifecycle phase (Develop, Validate, Operate). Defaults to "Develop"
        owner: Owner identifier (defaults to authenticated user)
        additional_metadata: Optional additional tracking metadata
        environment: Target environment (dev/staging/production)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating success
            - operation: Operation name
            - result: Tracking details
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        ValidationError: If input validation fails
        APIError: If API request fails
    
    Example:
        >>> result = await track_model(
        ...     client=client,
        ...     inventory_id="catalog-abc",
        ...     asset_id="model-123",
        ...     usecase_inventory_id="catalog-abc",
        ...     usecase_id="usecase-789",
        ...     version_number="1.0.0",
        ...     approach_id="approach-001",
        ...     phase="Develop"
        ... )
        >>> print(result["message"])
    """
    # Validate inputs
    if not inventory_id or not inventory_id.strip():
        raise ValidationError("Inventory ID cannot be empty", field="inventory_id")
    
    if not asset_id or not asset_id.strip():
        raise ValidationError("Asset ID cannot be empty", field="asset_id")
    
    if not usecase_inventory_id or not usecase_inventory_id.strip():
        raise ValidationError(
            "Use case inventory ID cannot be empty",
            field="usecase_inventory_id"
        )
    
    if not usecase_id or not usecase_id.strip():
        raise ValidationError("Use case ID cannot be empty", field="usecase_id")
    
    if not version_number or not version_number.strip():
        raise ValidationError("Version number cannot be empty", field="version_number")
    
    if not approach_id or not approach_id.strip():
        raise ValidationError("Approach ID cannot be empty", field="approach_id")
    
    # Validate phase
    valid_phases = ["Develop", "Validate", "Operate"]
    if phase not in valid_phases:
        raise ValidationError(
            f"Invalid phase '{phase}'. Must be one of: {', '.join(valid_phases)}",
            field="phase"
        )
    
    logger.info(
        f"Tracking model {asset_id} to use case {usecase_id} "
        f"(version: {version_number}, phase: {phase})"
    )
    
    # Prepare request body
    request_body: dict[str, Any] = {
        "usecase_inventory_id": usecase_inventory_id,
        "usecase_id": usecase_id,
        "version_details": {
            "version_number": version_number,
            "approach_id": approach_id
        }
    }
    
    if owner:
        request_body["owner"] = owner
    
    if additional_metadata:
        request_body["additional_metadata"] = additional_metadata
    
    # Prepare query parameters
    params = {}
    if phase:
        params["phase"] = phase
    
    # Make API request
    try:
        response = await client.post(
            path=f"/v1/aigov/inventories/{inventory_id}/assets/{asset_id}/track",
            params=params,
            json=request_body,
            environment=environment,
            api_key=api_key
        )
        
        result = {
            "success": True,
            "operation": "track_model",
            "result": {
                "inventory_id": inventory_id,
                "asset_id": asset_id,
                "usecase_inventory_id": usecase_inventory_id,
                "usecase_id": usecase_id,
                "version_number": version_number,
                "approach_id": approach_id,
                "phase": phase,
                "owner": owner
            },
            "message": (
                f"Successfully tracked model {asset_id} to use case {usecase_id} "
                f"(version: {version_number}, phase: {phase})"
            ),
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"Model {asset_id} tracked successfully to use case {usecase_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to track model: {str(e)}")
        raise

# Made with Bob
