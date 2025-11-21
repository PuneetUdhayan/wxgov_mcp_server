"""Token caching with automatic refresh for watsonx.governance MCP server."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional

from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class TokenCache:
    """
    Thread-safe token cache with automatic expiration tracking.
    """
    
    def __init__(self, refresh_buffer_seconds: int = 300):
        """
        Initialize token cache.
        
        Args:
            refresh_buffer_seconds: Refresh token this many seconds before expiry
        """
        self.refresh_buffer_seconds = refresh_buffer_seconds
        self._token: Optional[str] = None
        self._expires_at: Optional[datetime] = None
        self._lock = asyncio.Lock()
    
    async def get_token(self) -> Optional[str]:
        """
        Get cached token if valid.
        
        Returns:
            Cached token or None if expired/missing
        """
        async with self._lock:
            if self._token is None or self._expires_at is None:
                return None
            
            # Check if token needs refresh
            now = datetime.utcnow()
            refresh_time = self._expires_at - timedelta(seconds=self.refresh_buffer_seconds)
            
            if now >= refresh_time:
                logger.info("Token expired or needs refresh")
                return None
            
            logger.debug(f"Using cached token (expires at {self._expires_at})")
            return self._token
    
    async def set_token(self, token: str, expires_in: int) -> None:
        """
        Store token with expiration time.
        
        Args:
            token: Bearer token
            expires_in: Token lifetime in seconds
        """
        async with self._lock:
            self._token = token
            self._expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
            logger.info(f"Token cached (expires at {self._expires_at})")
    
    async def clear(self) -> None:
        """Clear cached token."""
        async with self._lock:
            self._token = None
            self._expires_at = None
            logger.info("Token cache cleared")
    
    @property
    def is_valid(self) -> bool:
        """Check if cached token is valid."""
        if self._token is None or self._expires_at is None:
            return False
        
        now = datetime.utcnow()
        refresh_time = self._expires_at - timedelta(seconds=self.refresh_buffer_seconds)
        return now < refresh_time

# Made with Bob
