"""Pydantic models for external model tool outputs."""

from typing import Any

from pydantic import BaseModel, Field


class ExternalModelResult(BaseModel):
    """Structured output for external model creation."""
    
    asset_id: str = Field(description="Created external model asset ID")
    name: str = Field(description="Model name")
    description: str = Field(description="Model description")
    inventory_id: str = Field(description="Inventory ID where model was created")
    model_type: str = Field(description="Type of model")
    external_model_provider: str = Field(description="External provider name")
    algorithm: str | None = Field(None, description="Algorithm used")
    input_type: str | None = Field(None, description="Input data type")
    deployment_details: dict[str, Any] | None = Field(None, description="Deployment information")
    created_at: str | None = Field(None, description="Creation timestamp")
    tags: list[str] | None = Field(None, description="Associated tags")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob
