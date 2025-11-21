"""Pydantic models for use case tool outputs."""

from pydantic import BaseModel, Field


class UseCaseResult(BaseModel):
    """Structured output for use case creation."""
    
    asset_id: str = Field(description="Created use case asset ID")
    name: str = Field(description="Use case name")
    description: str = Field(description="Use case description")
    inventory_id: str = Field(description="Inventory ID where entry was created")
    risk_level: str = Field(description="Risk level (low, medium, high)")
    status: str = Field(description="Current status (development, validation, production, retired)")
    created_at: str | None = Field(None, description="Creation timestamp")
    owner: str | None = Field(None, description="Owner identifier")
    tags: list[str] | None = Field(None, description="Associated tags")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob