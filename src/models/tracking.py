"""Pydantic models for model tracking tool outputs."""

from pydantic import BaseModel, Field


class TrackingResult(BaseModel):
    """Structured output for model tracking."""
    
    inventory_id: str = Field(description="Inventory ID where model resides")
    asset_id: str = Field(description="Model asset ID")
    usecase_id: str = Field(description="AI use case ID")
    version_number: str = Field(description="Version number")
    approach_id: str = Field(description="Approach ID")
    phase: str = Field(description="Lifecycle phase")
    owner: str | None = Field(None, description="Owner identifier")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob
