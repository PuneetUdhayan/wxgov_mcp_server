"""Pydantic models for workspace association tool outputs."""

from pydantic import BaseModel, Field


class WorkspaceAssociationResult(BaseModel):
    """Structured output for workspace association."""
    
    ai_usecase_id: str = Field(description="AI use case ID")
    inventory_id: str = Field(description="Inventory/catalog ID")
    phase_name: str = Field(description="Lifecycle phase")
    workspaces_count: int = Field(description="Number of workspaces associated")
    workspaces: list[dict[str, str]] = Field(description="Associated workspaces")
    message: str = Field(description="Success message")
    environment: str = Field(description="Target environment")

# Made with Bob
