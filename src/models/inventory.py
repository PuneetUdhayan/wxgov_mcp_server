"""Pydantic models for inventory tool outputs."""

from pydantic import BaseModel, Field


class Inventory(BaseModel):
    """Single inventory item."""
    
    inventory_id: str = Field(description="Inventory ID (GUID)")
    name: str = Field(description="Inventory name")
    description: str | None = Field(None, description="Inventory description")
    created_at: str | None = Field(None, description="Creation timestamp")
    owner: str | None = Field(None, description="Owner identifier")


class InventoryListResult(BaseModel):
    """Structured output for listing inventories."""
    
    inventories: list[Inventory] = Field(description="List of inventories")
    total_count: int = Field(description="Total number of inventories")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob