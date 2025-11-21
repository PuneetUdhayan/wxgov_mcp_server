"""IAM authentication client for watsonx.governance MCP server."""

import httpx
from typing import Optional

from src.auth.token_cache import TokenCache
from src.config import Config
from src.utils.exceptions import AuthenticationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class IAMClient:
    """
    Client for IBM IAM authentication service.
    Handles API key to bearer token conversion with caching.
    """
    
    def __init__(self, config: Config):
        """
        Initialize IAM client.
        
        Args:
            config: Configuration instance
        """
        self.config = config
        self.token_cache = TokenCache(config.token_refresh_buffer_seconds)
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=self.config.request_timeout_seconds,
                follow_redirects=True
            )
        return self._client
    
    async def close(self) -> None:
        """Close HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None
    
    async def get_access_token(
        self,
        api_key: Optional[str] = None,
        environment: Optional[str] = None,
        force_refresh: bool = False
    ) -> str:
        """
        Get access token from IAM service.
        Uses cached token if available and valid for the given API key.
        
        Args:
            api_key: API key (defaults to config)
            environment: Target environment (defaults to config)
            force_refresh: Force token refresh even if cached
            
        Returns:
            Bearer access token
            
        Raises:
            AuthenticationError: If authentication fails
        """
        # Get configuration and API key
        env_config = self.config.get_environment_config(environment)
        api_key = api_key or self.config.get_api_key(environment)
        
        # Check cache first (using API key as cache key)
        if not force_refresh:
            cached_token = await self.token_cache.get_token(api_key)
            if cached_token:
                return cached_token
        
        logger.info(f"Requesting new access token from IAM ({environment or self.config.environment})")
        
        # Request new token
        try:
            client = await self._get_client()
            
            response = await client.post(
                f"{env_config.iam_url}/identity/token",
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Accept": "application/json"
                },
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": api_key
                }
            )
            
            if response.status_code != 200:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get("errorMessage", error_detail)
                except Exception:
                    pass
                
                raise AuthenticationError(
                    f"IAM authentication failed: {error_detail}",
                    details={
                        "status_code": response.status_code,
                        "environment": environment or self.config.environment
                    }
                )
            
            token_data = response.json()
            access_token = token_data.get("access_token")
            expires_in = token_data.get("expires_in", 3600)
            
            if not access_token:
                raise AuthenticationError(
                    "No access token in IAM response",
                    details={"response": token_data}
                )
            
            # Cache the token with API key as cache key
            await self.token_cache.set_token(api_key, access_token, expires_in)
            
            logger.info(f"Successfully obtained access token (expires in {expires_in}s)")
            return access_token
            
        except httpx.HTTPError as e:
            raise AuthenticationError(
                f"HTTP error during IAM authentication: {str(e)}",
                details={"error_type": type(e).__name__}
            )
        except AuthenticationError:
            raise
        except Exception as e:
            raise AuthenticationError(
                f"Unexpected error during IAM authentication: {str(e)}",
                details={"error_type": type(e).__name__}
            )
    
    async def clear_cache(self, api_key: Optional[str] = None) -> None:
        """
        Clear cached token(s).
        
        Args:
            api_key: Optional API key to clear. If None, clears all tokens.
        """
        await self.token_cache.clear(api_key)
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

# Made with Bob
