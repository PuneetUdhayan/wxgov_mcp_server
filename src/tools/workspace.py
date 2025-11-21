"""Tool for associating workspaces with AI use cases in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.exceptions import ValidationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def associate_workspaces_to_use_case(
    client: WxGovClient,
    ai_usecase_id: str,
    inventory_id: str,
    workspaces: list[dict[str, str]],
    phase_name: str = "Develop",
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    Associate workspaces (projects/spaces) with an AI use case.
    
    Workspaces represent different environments where models are developed,
    validated, and deployed. This tool links them to an AI use case for tracking.
    
    Args:
        client: WxGov HTTP client
        ai_usecase_id: Model Entry Asset GUID (the AI use case ID)
        inventory_id: Catalog GUID where the AI use case resides
        workspaces: List of workspace dictionaries, each containing:
            - id: Workspace GUID
            - type: Workspace type ('project' or 'space')
            - name: Workspace name
        phase_name: Lifecycle phase (Develop, Validate, Operate). Defaults to "Develop"
        environment: Target environment (dev/staging/production)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating success
            - operation: Operation name
            - result: Association details
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        ValidationError: If input validation fails
        APIError: If API request fails
    
    Example:
        >>> workspaces = [
        ...     {"id": "proj-123", "type": "project", "name": "Dev Project"},
        ...     {"id": "space-456", "type": "space", "name": "Prod Space"}
        ... ]
        >>> result = await associate_workspaces_to_use_case(
        ...     client=client,
        ...     ai_usecase_id="usecase-789",
        ...     inventory_id="catalog-abc",
        ...     workspaces=workspaces,
        ...     phase_name="Develop"
        ... )
        >>> print(result["message"])
    """
    # Validate inputs
    if not ai_usecase_id or not ai_usecase_id.strip():
        raise ValidationError("AI use case ID cannot be empty", field="ai_usecase_id")
    
    if not inventory_id or not inventory_id.strip():
        raise ValidationError("Inventory ID cannot be empty", field="inventory_id")
    
    if not workspaces or len(workspaces) == 0:
        raise ValidationError("At least one workspace must be provided", field="workspaces")
    
    # Validate phase_name
    valid_phases = ["Develop", "Validate", "Operate"]
    if phase_name not in valid_phases:
        raise ValidationError(
            f"Invalid phase_name '{phase_name}'. Must be one of: {', '.join(valid_phases)}",
            field="phase_name"
        )
    
    # Validate workspace structure
    for idx, workspace in enumerate(workspaces):
        if not isinstance(workspace, dict):
            raise ValidationError(
                f"Workspace at index {idx} must be a dictionary",
                field=f"workspaces[{idx}]"
            )
        
        if "id" not in workspace or not workspace["id"]:
            raise ValidationError(
                f"Workspace at index {idx} must have an 'id' field",
                field=f"workspaces[{idx}].id"
            )
        
        if "type" not in workspace or not workspace["type"]:
            raise ValidationError(
                f"Workspace at index {idx} must have a 'type' field",
                field=f"workspaces[{idx}].type"
            )
        
        if workspace["type"] not in ["project", "space"]:
            raise ValidationError(
                f"Workspace type must be 'project' or 'space', got '{workspace['type']}'",
                field=f"workspaces[{idx}].type"
            )
        
        if "name" not in workspace or not workspace["name"]:
            raise ValidationError(
                f"Workspace at index {idx} must have a 'name' field",
                field=f"workspaces[{idx}].name"
            )
    
    logger.info(
        f"Associating {len(workspaces)} workspace(s) to AI use case {ai_usecase_id} "
        f"in phase {phase_name}"
    )
    
    # Prepare request body
    request_body = {
        "phase_name": phase_name,
        "workspaces": workspaces
    }
    
    # Make API request
    try:
        response = await client.post(
            path=f"/v1/aigov/factsheet/ai_usecases/{ai_usecase_id}/workspaces",
            params={"inventory_id": inventory_id},
            json=request_body,
            environment=environment,
            api_key=api_key
        )
        
        result = {
            "success": True,
            "operation": "associate_workspaces_to_use_case",
            "result": {
                "ai_usecase_id": ai_usecase_id,
                "inventory_id": inventory_id,
                "phase_name": phase_name,
                "workspaces_count": len(workspaces),
                "workspaces": workspaces
            },
            "message": (
                f"Successfully associated {len(workspaces)} workspace(s) to AI use case "
                f"{ai_usecase_id} in phase {phase_name}"
            ),
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"Workspaces associated successfully to use case {ai_usecase_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to associate workspaces: {str(e)}")
        raise

# Made with Bob
