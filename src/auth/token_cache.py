"""Token caching with automatic refresh for watsonx.governance MCP server."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional

from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class TokenCache:
    """
    Thread-safe token cache with automatic expiration tracking.
    Supports multiple API keys with separate token caches.
    """
    
    def __init__(self, refresh_buffer_seconds: int = 300):
        """
        Initialize token cache.
        
        Args:
            refresh_buffer_seconds: Refresh token this many seconds before expiry
        """
        self.refresh_buffer_seconds = refresh_buffer_seconds
        self._tokens: dict[str, str] = {}
        self._expires_at: dict[str, datetime] = {}
        self._lock = asyncio.Lock()
    
    def _get_cache_key(self, api_key: str) -> str:
        """
        Generate cache key from API key.
        
        Args:
            api_key: API key to hash
            
        Returns:
            Cache key (hash of API key for security)
        """
        import hashlib
        return hashlib.sha256(api_key.encode()).hexdigest()
    
    async def get_token(self, api_key: str) -> Optional[str]:
        """
        Get cached token if valid for the given API key.
        
        Args:
            api_key: API key to get token for
            
        Returns:
            Cached token or None if expired/missing
        """
        cache_key = self._get_cache_key(api_key)
        
        async with self._lock:
            if cache_key not in self._tokens or cache_key not in self._expires_at:
                return None
            
            # Check if token needs refresh
            now = datetime.utcnow()
            refresh_time = self._expires_at[cache_key] - timedelta(seconds=self.refresh_buffer_seconds)
            
            if now >= refresh_time:
                logger.info(f"Token expired or needs refresh for API key {cache_key[:8]}...")
                return None
            
            logger.debug(f"Using cached token for API key {cache_key[:8]}... (expires at {self._expires_at[cache_key]})")
            return self._tokens[cache_key]
    
    async def set_token(self, api_key: str, token: str, expires_in: int) -> None:
        """
        Store token with expiration time for the given API key.
        
        Args:
            api_key: API key to cache token for
            token: Bearer token
            expires_in: Token lifetime in seconds
        """
        cache_key = self._get_cache_key(api_key)
        
        async with self._lock:
            self._tokens[cache_key] = token
            self._expires_at[cache_key] = datetime.utcnow() + timedelta(seconds=expires_in)
            logger.info(f"Token cached for API key {cache_key[:8]}... (expires at {self._expires_at[cache_key]})")
    
    async def clear(self, api_key: Optional[str] = None) -> None:
        """
        Clear cached token(s).
        
        Args:
            api_key: Optional API key to clear. If None, clears all tokens.
        """
        async with self._lock:
            if api_key is None:
                self._tokens.clear()
                self._expires_at.clear()
                logger.info("All token caches cleared")
            else:
                cache_key = self._get_cache_key(api_key)
                self._tokens.pop(cache_key, None)
                self._expires_at.pop(cache_key, None)
                logger.info(f"Token cache cleared for API key {cache_key[:8]}...")
    
    def is_valid(self, api_key: str) -> bool:
        """
        Check if cached token is valid for the given API key.
        
        Args:
            api_key: API key to check
            
        Returns:
            True if token is valid, False otherwise
        """
        cache_key = self._get_cache_key(api_key)
        
        if cache_key not in self._tokens or cache_key not in self._expires_at:
            return False
        
        now = datetime.utcnow()
        refresh_time = self._expires_at[cache_key] - timedelta(seconds=self.refresh_buffer_seconds)
        return now < refresh_time

# Made with Bob
