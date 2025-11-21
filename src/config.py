"""Configuration management for watsonx.governance MCP server."""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

from src.utils.exceptions import ConfigurationError
from src.utils.logger import setup_logger

# Load .env file at module import time
# This ensures environment variables are available before Config is instantiated
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
    print(f"Loaded environment variables from {env_path}")
else:
    print(f"Warning: .env file not found at {env_path}")

logger = setup_logger(__name__)


class EnvironmentConfig(BaseModel):
    """Configuration for a specific environment."""
    
    api_url: str = Field(..., description="Base URL for watsonx.governance API")
    iam_url: str = Field(..., description="IBM IAM service URL")
    api_key_env_var: str = Field(..., description="Environment variable name for API key")


class Config(BaseSettings):
    """Main configuration class."""
    
    # Environment selection
    environment: str = Field(
        default="production",
        description="Target environment (dev, staging, production)"
    )
    
    # Configuration file path
    config_file: Path = Field(
        default=Path(__file__).parent.parent / "config" / "environments.yaml",
        description="Path to environments configuration file"
    )
    
    # Token management
    token_refresh_buffer_seconds: int = Field(
        default=300,
        description="Refresh token this many seconds before expiry"
    )
    
    # HTTP client settings
    request_timeout_seconds: int = Field(
        default=30,
        description="HTTP request timeout in seconds"
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts"
    )
    retry_delay_seconds: float = Field(
        default=1.0,
        description="Initial retry delay in seconds"
    )
    retry_max_delay_seconds: float = Field(
        default=10.0,
        description="Maximum retry delay in seconds"
    )
    retry_exponential_base: int = Field(
        default=2,
        description="Exponential backoff base"
    )
    
    class Config:
        env_prefix = "WXGOV_"
        case_sensitive = False
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Allow extra env vars (like API keys) that aren't Config fields
    
    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        self._environments: dict[str, EnvironmentConfig] = {}
        self._load_environments()
    
    def _load_environments(self) -> None:
        """Load environment configurations from YAML file."""
        if not self.config_file.exists():
            raise ConfigurationError(
                f"Configuration file not found: {self.config_file}",
                config_key="config_file"
            )
        
        try:
            with open(self.config_file, "r") as f:
                data = yaml.safe_load(f)
            
            # Load environment configurations
            environments = data.get("environments", {})
            for env_name, env_config in environments.items():
                self._environments[env_name] = EnvironmentConfig(**env_config)
            
            # Override settings from YAML if present
            if "default_environment" in data:
                self.environment = data["default_environment"]
            if "token_refresh_buffer_seconds" in data:
                self.token_refresh_buffer_seconds = data["token_refresh_buffer_seconds"]
            if "request_timeout_seconds" in data:
                self.request_timeout_seconds = data["request_timeout_seconds"]
            if "max_retries" in data:
                self.max_retries = data["max_retries"]
            if "retry_delay_seconds" in data:
                self.retry_delay_seconds = data["retry_delay_seconds"]
            if "retry_max_delay_seconds" in data:
                self.retry_max_delay_seconds = data["retry_max_delay_seconds"]
            if "retry_exponential_base" in data:
                self.retry_exponential_base = data["retry_exponential_base"]
            
            logger.info(f"Loaded configuration for environments: {list(self._environments.keys())}")
            
        except yaml.YAMLError as e:
            raise ConfigurationError(
                f"Failed to parse configuration file: {e}",
                config_key="config_file"
            )
        except Exception as e:
            raise ConfigurationError(
                f"Failed to load configuration: {e}",
                config_key="config_file"
            )
    
    def get_environment_config(self, environment: str | None = None) -> EnvironmentConfig:
        """
        Get configuration for a specific environment.
        
        Args:
            environment: Environment name (defaults to current environment)
            
        Returns:
            Environment configuration
            
        Raises:
            ConfigurationError: If environment is not configured
        """
        env = environment or self.environment
        
        if env not in self._environments:
            raise ConfigurationError(
                f"Environment '{env}' not configured. Available: {list(self._environments.keys())}",
                config_key="environment"
            )
        
        return self._environments[env]
    
    def get_api_key(self, environment: str | None = None) -> str:
        """
        Get API key for a specific environment.
        
        Args:
            environment: Environment name (defaults to current environment)
            
        Returns:
            API key
            
        Raises:
            ConfigurationError: If API key is not set
        """
        env_config = self.get_environment_config(environment)
        api_key = os.getenv(env_config.api_key_env_var)
        
        if not api_key:
            raise ConfigurationError(
                f"API key not found. Please set {env_config.api_key_env_var} environment variable",
                config_key=env_config.api_key_env_var
            )
        
        return api_key
    
    @property
    def api_url(self) -> str:
        """Get API URL for current environment."""
        return self.get_environment_config().api_url
    
    @property
    def iam_url(self) -> str:
        """Get IAM URL for current environment."""
        return self.get_environment_config().iam_url
    
    @property
    def api_key(self) -> str:
        """Get API key for current environment."""
        return self.get_api_key()


# Global configuration instance
_config: Config | None = None


def get_config() -> Config:
    """
    Get global configuration instance.
    
    Returns:
        Configuration instance
    """
    global _config
    if _config is None:
        _config = Config()
    return _config


def reset_config() -> None:
    """Reset global configuration instance (useful for testing)."""
    global _config
    _config = None

# Made with Bob
