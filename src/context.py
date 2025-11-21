"""Application context for FastMCP server."""

from dataclasses import dataclass

from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import Config


@dataclass
class AppContext:
    """
    Application context with typed dependencies.
    
    This context is initialized during server startup via the lifespan
    manager and is available to all tools and resources through Context injection.
    
    Attributes:
        config: Configuration instance with environment settings
        iam_client: IAM authentication client for token management
        wxgov_client: HTTP client for watsonx.governance API
    """
    
    config: Config
    iam_client: IAMClient
    wxgov_client: WxGovClient

# Made with Bob
