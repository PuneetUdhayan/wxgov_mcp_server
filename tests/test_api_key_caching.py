"""Test API key parameter and token caching functionality."""

import asyncio
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.auth.iam_client import IAMClient
from src.auth.token_cache import TokenCache
from src.config import Config


class TestTokenCache:
    """Test TokenCache with multiple API keys."""
    
    @pytest.mark.asyncio
    async def test_cache_multiple_api_keys(self):
        """Test that different API keys have separate token caches."""
        cache = TokenCache()
        
        api_key1 = "test-api-key-1"
        api_key2 = "test-api-key-2"
        token1 = "token-for-key-1"
        token2 = "token-for-key-2"
        
        # Set tokens for different API keys
        await cache.set_token(api_key1, token1, 3600)
        await cache.set_token(api_key2, token2, 3600)
        
        # Verify each API key gets its own token
        cached_token1 = await cache.get_token(api_key1)
        cached_token2 = await cache.get_token(api_key2)
        
        assert cached_token1 == token1
        assert cached_token2 == token2
        assert cached_token1 != cached_token2
    
    @pytest.mark.asyncio
    async def test_cache_key_hashing(self):
        """Test that API keys are hashed for security."""
        cache = TokenCache()
        
        api_key = "sensitive-api-key"
        token = "test-token"
        
        await cache.set_token(api_key, token, 3600)
        
        # Verify the API key itself is not stored
        assert api_key not in cache._tokens
        
        # Verify we can retrieve the token
        cached_token = await cache.get_token(api_key)
        assert cached_token == token
    
    @pytest.mark.asyncio
    async def test_clear_specific_api_key(self):
        """Test clearing cache for a specific API key."""
        cache = TokenCache()
        
        api_key1 = "test-api-key-1"
        api_key2 = "test-api-key-2"
        token1 = "token-for-key-1"
        token2 = "token-for-key-2"
        
        await cache.set_token(api_key1, token1, 3600)
        await cache.set_token(api_key2, token2, 3600)
        
        # Clear only api_key1
        await cache.clear(api_key1)
        
        # Verify api_key1 is cleared but api_key2 remains
        assert await cache.get_token(api_key1) is None
        assert await cache.get_token(api_key2) == token2
    
    @pytest.mark.asyncio
    async def test_clear_all_api_keys(self):
        """Test clearing all cached tokens."""
        cache = TokenCache()
        
        api_key1 = "test-api-key-1"
        api_key2 = "test-api-key-2"
        
        await cache.set_token(api_key1, "token1", 3600)
        await cache.set_token(api_key2, "token2", 3600)
        
        # Clear all
        await cache.clear()
        
        # Verify all are cleared
        assert await cache.get_token(api_key1) is None
        assert await cache.get_token(api_key2) is None
    
    @pytest.mark.asyncio
    async def test_token_expiration(self):
        """Test that expired tokens are not returned."""
        cache = TokenCache(refresh_buffer_seconds=0)
        
        api_key = "test-api-key"
        token = "test-token"
        
        # Set token with very short expiry
        await cache.set_token(api_key, token, 1)
        
        # Token should be available immediately
        assert await cache.get_token(api_key) == token
        
        # Wait for expiration
        await asyncio.sleep(1.1)
        
        # Token should be expired
        assert await cache.get_token(api_key) is None


class TestIAMClient:
    """Test IAMClient with API key parameter."""
    
    @pytest.mark.asyncio
    async def test_get_access_token_with_api_key(self):
        """Test getting access token with explicit API key."""
        config = MagicMock(spec=Config)
        config.get_environment_config.return_value = MagicMock(
            iam_url="https://iam.test.cloud.ibm.com"
        )
        config.get_api_key.return_value = "default-api-key"
        config.environment = "test"
        
        iam_client = IAMClient(config)
        
        # Mock HTTP client
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "access_token": "test-token",
            "expires_in": 3600
        }
        
        mock_http_client = AsyncMock()
        mock_http_client.post.return_value = mock_response
        iam_client._client = mock_http_client
        
        # Get token with explicit API key
        custom_api_key = "custom-api-key"
        token = await iam_client.get_access_token(api_key=custom_api_key)
        
        assert token == "test-token"
        
        # Verify the custom API key was used
        call_args = mock_http_client.post.call_args
        assert call_args[1]["data"]["apikey"] == custom_api_key
    
    @pytest.mark.asyncio
    async def test_token_caching_per_api_key(self):
        """Test that tokens are cached per API key."""
        config = MagicMock(spec=Config)
        config.get_environment_config.return_value = MagicMock(
            iam_url="https://iam.test.cloud.ibm.com"
        )
        config.environment = "test"
        
        iam_client = IAMClient(config)
        
        # Mock HTTP client
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "access_token": "test-token",
            "expires_in": 3600
        }
        
        mock_http_client = AsyncMock()
        mock_http_client.post.return_value = mock_response
        iam_client._client = mock_http_client
        
        api_key1 = "api-key-1"
        api_key2 = "api-key-2"
        
        # Get tokens for different API keys
        token1 = await iam_client.get_access_token(api_key=api_key1)
        token2 = await iam_client.get_access_token(api_key=api_key2)
        
        # Both should succeed
        assert token1 == "test-token"
        assert token2 == "test-token"
        
        # Should have made 2 API calls (one for each key)
        assert mock_http_client.post.call_count == 2
        
        # Get token again for api_key1 (should use cache)
        token1_cached = await iam_client.get_access_token(api_key=api_key1)
        assert token1_cached == "test-token"
        
        # Should still be 2 API calls (cached)
        assert mock_http_client.post.call_count == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

# Made with Bob
