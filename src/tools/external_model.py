"""Tool for creating external models (model stubs) in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.exceptions import ValidationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def create_external_model(
    client: WxGovClient,
    name: str,
    description: str,
    inventory_id: str,
    model_type: str,
    external_model_provider: str,
    input_type: Optional[str] = None,
    algorithm: Optional[str] = None,
    deployment_details: Optional[dict[str, Any]] = None,
    training_data_reference: Optional[dict[str, Any]] = None,
    schemas: Optional[dict[str, Any]] = None,
    tags: Optional[list[str]] = None,
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    Create an external model (Model Stub) in watsonx.governance.
    
    External models are AI models managed outside of watsonx.ai but tracked
    in watsonx.governance for compliance and governance purposes.
    
    Args:
        client: WxGov HTTP client
        name: Model name
        description: Model description
        inventory_id: Target inventory GUID
        model_type: Type of model (e.g., 'classification', 'regression', 'clustering')
        external_model_provider: Provider name (e.g., 'AWS SageMaker', 'Azure ML', 'Custom')
        input_type: Input data type (e.g., 'structured', 'unstructured', 'text', 'image')
        algorithm: Algorithm used (e.g., 'random_forest', 'neural_network', 'xgboost')
        deployment_details: Optional deployment information (endpoint URL, version, etc.)
        training_data_reference: Optional reference to training data
        schemas: Optional input/output schemas
        tags: Optional list of tags for categorization
        environment: Target environment (dev/staging/production)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating success
            - operation: Operation name
            - result: Created external model details including asset_id
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        ValidationError: If input validation fails
        APIError: If API request fails
    
    Example:
        >>> result = await create_external_model(
        ...     client=client,
        ...     name="Fraud Detection Model v1.2",
        ...     description="XGBoost model for fraud detection",
        ...     inventory_id="abc-123-def",
        ...     model_type="classification",
        ...     external_model_provider="AWS SageMaker",
        ...     algorithm="xgboost",
        ...     deployment_details={"endpoint": "https://api.example.com/predict"}
        ... )
        >>> print(result["result"]["asset_id"])
    """
    # Validate inputs
    if not name or not name.strip():
        raise ValidationError("Model name cannot be empty", field="name")
    
    if not description or not description.strip():
        raise ValidationError("Model description cannot be empty", field="description")
    
    if not inventory_id or not inventory_id.strip():
        raise ValidationError("Inventory ID cannot be empty", field="inventory_id")
    
    if not model_type or not model_type.strip():
        raise ValidationError("Model type cannot be empty", field="model_type")
    
    if not external_model_provider or not external_model_provider.strip():
        raise ValidationError(
            "External model provider cannot be empty",
            field="external_model_provider"
        )
    
    logger.info(f"Creating external model: {name} in inventory {inventory_id}")
    
    # Prepare request body
    request_body: dict[str, Any] = {
        "name": name.strip(),
        "description": description.strip(),
        "model_type": model_type.strip(),
        "external_model_provider": external_model_provider.strip()
    }
    
    if input_type:
        request_body["input_type"] = input_type.strip()
    
    if algorithm:
        request_body["algorithm"] = algorithm.strip()
    
    if deployment_details:
        request_body["deployment_details"] = deployment_details
    
    if training_data_reference:
        request_body["training_data_reference"] = training_data_reference
    
    if schemas:
        request_body["schemas"] = schemas
    
    if tags:
        request_body["tags"] = [tag.strip() for tag in tags if tag.strip()]
    
    # Make API request
    try:
        response = await client.put(
            path="/v1/aigov/model_inventory/model_stub",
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
            "operation": "create_external_model",
            "result": {
                "asset_id": asset_id,
                "name": name,
                "description": description,
                "inventory_id": inventory_id,
                "model_type": model_type,
                "external_model_provider": external_model_provider,
                "algorithm": algorithm,
                "created_at": created_at,
                "tags": tags
            },
            "message": f"Successfully created external model '{name}' in inventory {inventory_id}",
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"External model created successfully: {asset_id}")
        return result
        
    except Exception as e:
        logger.error(f"Failed to create external model: {str(e)}")
        raise

# Made with Bob
