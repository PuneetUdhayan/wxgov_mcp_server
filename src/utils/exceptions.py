"""Custom exceptions for watsonx.governance MCP server."""


class WxGovError(Exception):
    """Base exception for watsonx.governance operations."""
    pass


class AuthenticationError(WxGovError):
    """Raised when IAM authentication fails."""
    
    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class APIError(WxGovError):
    """Raised when API request fails."""
    
    def __init__(self, status_code: int, message: str, details: dict | None = None):
        self.status_code = status_code
        self.message = message
        self.details = details or {}
        super().__init__(f"API Error {status_code}: {message}")


class ValidationError(WxGovError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, field: str | None = None):
        self.message = message
        self.field = field
        super().__init__(message)


class ConfigurationError(WxGovError):
    """Raised when configuration is invalid or missing."""
    
    def __init__(self, message: str, config_key: str | None = None):
        self.message = message
        self.config_key = config_key
        super().__init__(message)


class TokenExpiredError(AuthenticationError):
    """Raised when authentication token has expired."""
    
    def __init__(self, message: str = "Authentication token has expired"):
        super().__init__(message)

# Made with Bob
