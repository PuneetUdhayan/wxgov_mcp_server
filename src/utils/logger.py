"""Logging configuration for watsonx.governance MCP server."""

import logging
import sys
from typing import Any


def setup_logger(name: str = "wxgov_mcp_server", level: int = logging.INFO) -> logging.Logger:
    """
    Set up a logger with structured formatting.
    
    Args:
        name: Logger name
        level: Logging level
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger
    
    # Create console handler - use stderr to avoid interfering with MCP protocol on stdout
    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(level)
    
    # Create formatter
    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger


def log_operation(logger: logging.Logger, operation: str, **context: Any) -> None:
    """
    Log an operation with context.
    
    Args:
        logger: Logger instance
        operation: Operation name
        **context: Additional context to log
    """
    context_str = " ".join(f"{k}={v}" for k, v in context.items())
    logger.info(f"[{operation}] {context_str}")


def log_error(logger: logging.Logger, operation: str, error: Exception, **context: Any) -> None:
    """
    Log an error with context.
    
    Args:
        logger: Logger instance
        operation: Operation name
        error: Exception that occurred
        **context: Additional context to log
    """
    context_str = " ".join(f"{k}={v}" for k, v in context.items())
    logger.error(f"[{operation}] Error: {str(error)} {context_str}", exc_info=True)


# Create default logger
default_logger = setup_logger()

# Made with Bob
