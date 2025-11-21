"""Tool for listing inventories in watsonx.governance."""

from typing import Any, Optional

from src.client.wxgov_client import WxGovClient
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def list_inventories(
    client: WxGovClient,
    limit: int = 50,
    skip: int = 0,
    name: Optional[str] = None,
    environment: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict[str, Any]:
    """
    List all inventories (categories) in watsonx.governance.
    
    Inventories are containers that organize AI assets and use cases.
    They were previously called "catalogs" but are now referred to as "inventories".
    
    Args:
        client: WxGov HTTP client
        limit: Maximum number of inventories to return (default: 50)
        skip: Number of inventories to skip for pagination (default: 0)
        name: Optional filter by inventory name
        environment: Target environment (dev/staging/production)
        api_key: Optional API key (defaults to environment variable)
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating success
            - operation: Operation name
            - result: List of inventories with details
            - message: Human-readable success message
            - metadata: Additional execution metadata
    
    Raises:
        APIError: If API request fails
    
    Example:
        >>> result = await list_inventories(
        ...     client=client,
        ...     limit=10,
        ...     name="Production"
        ... )
        >>> for inventory in result["result"]["inventories"]:
        ...     print(f"{inventory['name']}: {inventory['inventory_id']}")
    """
    logger.info(f"Listing inventories (limit: {limit}, skip: {skip})")
    
    # Prepare query parameters
    params: dict[str, Any] = {
        "limit": limit,
        "skip": skip
    }
    
    if name:
        params["name"] = name
    
    # Make API request
    try:
        response = await client.get(
            path="/v1/aigov/inventories",
            params=params,
            environment=environment,
            api_key=api_key
        )
        
        # Extract inventories from response
        # The API returns catalogs in the response
        catalogs = response.get("catalogs", [])
        
        # Transform to inventory format
        inventories = []
        for catalog in catalogs:
            # Extract metadata and entity from nested structure
            metadata = catalog.get("metadata", {})
            entity = catalog.get("entity", {})
            
            inventory = {
                "inventory_id": metadata.get("guid") or catalog.get("catalog_id"),
                "name": entity.get("name", ""),
                "description": entity.get("description"),
                "created_at": metadata.get("create_time"),
                "owner": metadata.get("creator_id")
            }
            inventories.append(inventory)
        
        total_count = response.get("total_count", len(inventories))
        
        result = {
            "success": True,
            "operation": "list_inventories",
            "result": {
                "inventories": inventories,
                "total_count": total_count,
                "limit": limit,
                "skip": skip
            },
            "message": f"Successfully retrieved {len(inventories)} inventories (total: {total_count})",
            "metadata": {
                "environment": environment or client.config.environment,
                "raw_response": response
            }
        }
        
        logger.info(f"Retrieved {len(inventories)} inventories successfully")
        return result
        
    except Exception as e:
        logger.error(f"Failed to list inventories: {str(e)}")
        raise

# Made with Bob