"""Tests for watsonx.governance MCP server tools."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import Config
from src.tools.external_model import create_external_model
from src.tools.model_entry import create_model_entry
from src.tools.tracking import track_model
from src.tools.workspace import associate_workspaces_to_use_case
from src.utils.exceptions import ValidationError


@pytest.fixture
def mock_config():
    """Create a mock configuration."""
    config = MagicMock(spec=Config)
    config.environment = "production"
    config.request_timeout_seconds = 30
    config.max_retries = 3
    return config


@pytest.fixture
def mock_iam_client(mock_config):
    """Create a mock IAM client."""
    client = MagicMock(spec=IAMClient)
    client.config = mock_config
    client.get_access_token = AsyncMock(return_value="mock_token")
    return client


@pytest.fixture
def mock_wxgov_client(mock_config, mock_iam_client):
    """Create a mock WxGov client."""
    client = MagicMock(spec=WxGovClient)
    client.config = mock_config
    client.iam_client = mock_iam_client
    return client


class TestCreateModelEntry:
    """Tests for create_model_entry tool."""
    
    @pytest.mark.asyncio
    async def test_create_model_entry_success(self, mock_wxgov_client):
        """Test successful model entry creation."""
        # Mock API response
        mock_wxgov_client.post = AsyncMock(return_value={
            "metadata": {
                "asset_id": "test-asset-123",
                "created_at": "2025-11-20T12:00:00Z"
            }
        })
        
        # Call the tool
        result = await create_model_entry(
            client=mock_wxgov_client,
            name="Test Model",
            description="Test Description",
            catalog_id="catalog-123",
            risk_level="low",
            status="development"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["operation"] == "create_model_entry"
        assert result["result"]["asset_id"] == "test-asset-123"
        assert result["result"]["name"] == "Test Model"
        assert "Successfully created model entry" in result["message"]
        
        # Verify API was called correctly
        mock_wxgov_client.post.assert_called_once()
        call_args = mock_wxgov_client.post.call_args
        assert call_args[1]["path"] == "/v1/aigov/model_inventory/model_entries"
        assert call_args[1]["params"]["catalog_id"] == "catalog-123"
    
    @pytest.mark.asyncio
    async def test_create_model_entry_validation_error(self, mock_wxgov_client):
        """Test validation error for empty name."""
        with pytest.raises(ValidationError) as exc_info:
            await create_model_entry(
                client=mock_wxgov_client,
                name="",
                description="Test Description",
                catalog_id="catalog-123"
            )
        
        assert "name cannot be empty" in str(exc_info.value)
        assert exc_info.value.field == "name"
    
    @pytest.mark.asyncio
    async def test_create_model_entry_invalid_risk_level(self, mock_wxgov_client):
        """Test validation error for invalid risk level."""
        with pytest.raises(ValidationError) as exc_info:
            await create_model_entry(
                client=mock_wxgov_client,
                name="Test Model",
                description="Test Description",
                catalog_id="catalog-123",
                risk_level="invalid"
            )
        
        assert "Invalid risk_level" in str(exc_info.value)
        assert exc_info.value.field == "risk_level"


class TestCreateExternalModel:
    """Tests for create_external_model tool."""
    
    @pytest.mark.asyncio
    async def test_create_external_model_success(self, mock_wxgov_client):
        """Test successful external model creation."""
        # Mock API response
        mock_wxgov_client.put = AsyncMock(return_value={
            "metadata": {
                "asset_id": "model-asset-456",
                "created_at": "2025-11-20T12:00:00Z"
            }
        })
        
        # Call the tool
        result = await create_external_model(
            client=mock_wxgov_client,
            name="Test External Model",
            description="Test Description",
            catalog_id="catalog-123",
            model_type="classification",
            external_model_provider="AWS SageMaker"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["operation"] == "create_external_model"
        assert result["result"]["asset_id"] == "model-asset-456"
        assert result["result"]["model_type"] == "classification"
        
        # Verify API was called correctly
        mock_wxgov_client.put.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_external_model_validation_error(self, mock_wxgov_client):
        """Test validation error for missing provider."""
        with pytest.raises(ValidationError) as exc_info:
            await create_external_model(
                client=mock_wxgov_client,
                name="Test Model",
                description="Test Description",
                catalog_id="catalog-123",
                model_type="classification",
                external_model_provider=""
            )
        
        assert "provider cannot be empty" in str(exc_info.value)


class TestAssociateWorkspaces:
    """Tests for associate_workspaces_to_use_case tool."""
    
    @pytest.mark.asyncio
    async def test_associate_workspaces_success(self, mock_wxgov_client):
        """Test successful workspace association."""
        # Mock API response
        mock_wxgov_client.post = AsyncMock(return_value={
            "status": "success"
        })
        
        workspaces = [
            {"id": "proj-123", "type": "project", "name": "Dev Project"}
        ]
        
        # Call the tool
        result = await associate_workspaces_to_use_case(
            client=mock_wxgov_client,
            ai_usecase_id="usecase-789",
            inventory_id="catalog-123",
            workspaces=workspaces,
            phase_name="Develop"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["operation"] == "associate_workspaces_to_use_case"
        assert result["result"]["workspaces_count"] == 1
        assert result["result"]["phase_name"] == "Develop"
    
    @pytest.mark.asyncio
    async def test_associate_workspaces_invalid_phase(self, mock_wxgov_client):
        """Test validation error for invalid phase."""
        workspaces = [
            {"id": "proj-123", "type": "project", "name": "Dev Project"}
        ]
        
        with pytest.raises(ValidationError) as exc_info:
            await associate_workspaces_to_use_case(
                client=mock_wxgov_client,
                ai_usecase_id="usecase-789",
                inventory_id="catalog-123",
                workspaces=workspaces,
                phase_name="InvalidPhase"
            )
        
        assert "Invalid phase_name" in str(exc_info.value)


class TestTrackModel:
    """Tests for track_model tool."""
    
    @pytest.mark.asyncio
    async def test_track_model_success(self, mock_wxgov_client):
        """Test successful model tracking."""
        # Mock API response
        mock_wxgov_client.post = AsyncMock(return_value={
            "status": "success"
        })
        
        # Call the tool
        result = await track_model(
            client=mock_wxgov_client,
            inventory_id="catalog-123",
            asset_id="model-456",
            usecase_inventory_id="catalog-123",
            usecase_id="usecase-789",
            version_number="1.0.0",
            approach_id="approach-001",
            phase="Develop"
        )
        
        # Assertions
        assert result["success"] is True
        assert result["operation"] == "track_model"
        assert result["result"]["version_number"] == "1.0.0"
        assert result["result"]["phase"] == "Develop"
    
    @pytest.mark.asyncio
    async def test_track_model_validation_error(self, mock_wxgov_client):
        """Test validation error for empty version."""
        with pytest.raises(ValidationError) as exc_info:
            await track_model(
                client=mock_wxgov_client,
                inventory_id="catalog-123",
                asset_id="model-456",
                usecase_inventory_id="catalog-123",
                usecase_id="usecase-789",
                version_number="",
                approach_id="approach-001"
            )
        
        assert "version_number cannot be empty" in str(exc_info.value)

# Made with Bob
