"""Pydantic models for model entry tool outputs."""

from pydantic import BaseModel, Field


class ModelEntryResult(BaseModel):
    """Structured output for model entry creation."""
    
    asset_id: str = Field(description="Created model entry asset ID")
    name: str = Field(description="Model entry name")
    description: str = Field(description="Model entry description")
    catalog_id: str = Field(description="Catalog ID where entry was created")
    risk_level: str = Field(description="Risk level (low, medium, high)")
    status: str = Field(description="Current status (development, validation, production, retired)")
    created_at: str | None = Field(None, description="Creation timestamp")
    owner: str | None = Field(None, description="Owner identifier")
    tags: list[str] | None = Field(None, description="Associated tags")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob
