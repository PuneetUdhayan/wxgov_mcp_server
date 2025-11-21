"""HTTP client for watsonx.governance API."""

import asyncio
from typing import Any, Optional

import httpx

from src.auth.iam_client import IAMClient
from src.config import Config
from src.utils.exceptions import APIError, AuthenticationError
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class WxGovClient:
    """
    HTTP client for watsonx.governance API with authentication and retry logic.
    """
    
    def __init__(self, config: Config, iam_client: IAMClient):
        """
        Initialize watsonx.governance client.
        
        Args:
            config: Configuration instance
            iam_client: IAM authentication client
        """
        self.config = config
        self.iam_client = iam_client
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
    
    async def _make_request(
        self,
        method: str,
        path: str,
        environment: Optional[str] = None,
        api_key: Optional[str] = None,
        **kwargs: Any
    ) -> dict[str, Any]:
        """
        Make authenticated HTTP request with retry logic.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            path: API path (e.g., /v1/aigov/model_inventory/use_cases)
            environment: Target environment
            api_key: API key for authentication
            **kwargs: Additional arguments for httpx request
            
        Returns:
            Response JSON data
            
        Raises:
            APIError: If request fails
            AuthenticationError: If authentication fails
        """
        env_config = self.config.get_environment_config(environment)
        url = f"{env_config.api_url}{path}"
        
        # Get access token
        access_token = await self.iam_client.get_access_token(
            api_key=api_key,
            environment=environment
        )
        
        # Prepare headers
        headers = kwargs.pop("headers", {})
        headers.update({
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
        
        # Retry logic
        last_exception: Optional[Exception] = None
        
        for attempt in range(self.config.max_retries):
            try:
                client = await self._get_client()
                
                logger.info(f"Making {method} request to {path} (attempt {attempt + 1}/{self.config.max_retries})")
                
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    **kwargs
                )
                
                # Handle successful responses
                if 200 <= response.status_code < 300:
                    logger.info(f"Request successful: {method} {path} -> {response.status_code}")
                    logger.info(f"Request response body: {method} {path} -> {response.json()}")
                    
                    # Return JSON if available
                    if response.content:
                        try:
                            return response.json()
                        except Exception:
                            return {"status": "success", "status_code": response.status_code}
                    return {"status": "success", "status_code": response.status_code}
                
                # Handle authentication errors (retry with new token)
                if response.status_code == 401:
                    logger.warning("Authentication failed, refreshing token")
                    access_token = await self.iam_client.get_access_token(
                        api_key=api_key,
                        environment=environment,
                        force_refresh=True
                    )
                    headers["Authorization"] = f"Bearer {access_token}"
                    continue
                
                # Handle rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", self.config.retry_delay_seconds))
                    logger.warning(f"Rate limited, waiting {retry_after}s")
                    await asyncio.sleep(retry_after)
                    continue
                
                # Handle server errors (retry with backoff)
                if response.status_code >= 500:
                    delay = min(
                        self.config.retry_delay_seconds * (self.config.retry_exponential_base ** attempt),
                        self.config.retry_max_delay_seconds
                    )
                    logger.warning(f"Server error {response.status_code}, retrying in {delay}s")
                    await asyncio.sleep(delay)
                    continue
                
                # Handle client errors (don't retry)
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get("message", error_json.get("error", error_detail))
                except Exception:
                    pass
                
                raise APIError(
                    status_code=response.status_code,
                    message=error_detail,
                    details={
                        "method": method,
                        "path": path,
                        "environment": environment or self.config.environment
                    }
                )
                
            except httpx.TimeoutException as e:
                last_exception = e
                delay = min(
                    self.config.retry_delay_seconds * (self.config.retry_exponential_base ** attempt),
                    self.config.retry_max_delay_seconds
                )
                logger.warning(f"Request timeout, retrying in {delay}s")
                await asyncio.sleep(delay)
                
            except httpx.NetworkError as e:
                last_exception = e
                delay = min(
                    self.config.retry_delay_seconds * (self.config.retry_exponential_base ** attempt),
                    self.config.retry_max_delay_seconds
                )
                logger.warning(f"Network error, retrying in {delay}s")
                await asyncio.sleep(delay)
                
            except (APIError, AuthenticationError):
                raise
                
            except Exception as e:
                raise APIError(
                    status_code=0,
                    message=f"Unexpected error: {str(e)}",
                    details={
                        "method": method,
                        "path": path,
                        "error_type": type(e).__name__
                    }
                )
        
        # All retries exhausted
        raise APIError(
            status_code=0,
            message=f"Request failed after {self.config.max_retries} attempts: {str(last_exception)}",
            details={
                "method": method,
                "path": path,
                "last_error": str(last_exception)
            }
        )
    
    async def get(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make GET request."""
        return await self._make_request("GET", path, **kwargs)
    
    async def post(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make POST request."""
        return await self._make_request("POST", path, **kwargs)
    
    async def put(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make PUT request."""
        return await self._make_request("PUT", path, **kwargs)
    
    async def delete(self, path: str, **kwargs: Any) -> dict[str, Any]:
        """Make DELETE request."""
        return await self._make_request("DELETE", path, **kwargs)
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

# Made with Bob
