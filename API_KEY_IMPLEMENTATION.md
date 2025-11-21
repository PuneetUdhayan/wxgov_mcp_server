# API Key Parameter Implementation

## Overview

This document describes the implementation of API key parameters across all functions with per-API-key token caching.

## Changes Made

### 1. TokenCache (`src/auth/token_cache.py`)

**Enhanced to support multiple API keys with separate token caches:**

- Changed from single token storage to dictionary-based storage keyed by API key hash
- API keys are hashed using SHA-256 for security (not stored in plain text)
- Each API key maintains its own token and expiration time
- Methods updated:
  - `get_token(api_key)` - Retrieves cached token for specific API key
  - `set_token(api_key, token, expires_in)` - Caches token for specific API key
  - `clear(api_key=None)` - Clears specific API key or all tokens
  - `is_valid(api_key)` - Checks if token is valid for specific API key

**Benefits:**
- Multiple users/services can use the same server with different API keys
- Each API key gets its own token cache
- Tokens don't interfere with each other
- Secure storage (API keys are hashed)

### 2. IAMClient (`src/auth/iam_client.py`)

**Updated to cache tokens per API key:**

- `get_access_token()` now uses the API key as the cache key
- Token retrieval checks cache using the provided API key
- Token storage associates the token with the specific API key
- `clear_cache(api_key=None)` can clear specific API key or all tokens

**Benefits:**
- Automatic token caching per API key
- Reduced IAM API calls (tokens are reused)
- Better performance for multi-user scenarios

### 3. WxGovClient (`src/client/wxgov_client.py`)

**Already supported API key parameter:**

- `_make_request()` accepts `api_key` parameter
- Passes API key to `iam_client.get_access_token()`
- All convenience methods (get, post, put, delete) support `api_key` via `**kwargs`

### 4. Tool Functions

**All tool functions already support the `api_key` parameter:**

- `list_inventories()` - src/tools/inventory.py
- `create_use_case()` - src/tools/use_case.py
- `create_external_model()` - src/tools/external_model.py
- `track_model()` - src/tools/tracking.py
- `associate_workspaces_to_use_case()` - src/tools/workspace.py

**Usage pattern:**
```python
result = await tool_function(
    client=wxgov_client,
    # ... other parameters ...
    api_key="your-api-key-here"  # Optional, uses env var if not provided
)
```

## Usage Examples

### Example 1: Using Default API Key

```python
from src.config import Config
from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.tools.inventory import list_inventories

# Initialize clients (uses WXGOV_API_KEY from environment)
config = Config()
iam_client = IAMClient(config)
wxgov_client = WxGovClient(config, iam_client)

# Use default API key from environment
result = await list_inventories(client=wxgov_client, limit=10)
```

### Example 2: Using Explicit API Key

```python
# Use explicit API key parameter
custom_api_key = "your-custom-api-key"

result = await list_inventories(
    client=wxgov_client,
    limit=10,
    api_key=custom_api_key  # Explicit API key
)
```

### Example 3: Multiple API Keys with Caching

```python
api_key_1 = "user-1-api-key"
api_key_2 = "user-2-api-key"

# First request with API key 1 (fetches new token)
result1 = await list_inventories(client=wxgov_client, api_key=api_key_1)

# Second request with API key 1 (uses cached token)
result2 = await list_inventories(client=wxgov_client, api_key=api_key_1)

# Request with API key 2 (fetches new token for this key)
result3 = await list_inventories(client=wxgov_client, api_key=api_key_2)

# Another request with API key 1 (still uses cached token)
result4 = await list_inventories(client=wxgov_client, api_key=api_key_1)
```

## Token Caching Behavior

### Cache Key Generation
- API keys are hashed using SHA-256
- Hash is used as the cache key (not the API key itself)
- Provides security by not storing API keys in plain text

### Cache Lifecycle
1. **First Request**: Token is fetched from IAM and cached
2. **Subsequent Requests**: Cached token is used (no IAM call)
3. **Token Expiration**: When token expires, new token is fetched automatically
4. **Multiple API Keys**: Each API key has its own independent cache

### Cache Expiration
- Tokens are cached with their expiration time
- Default refresh buffer: 300 seconds (5 minutes) before expiry
- Expired tokens are automatically refreshed on next request

## Testing

### Manual Test Script
Run the manual test to verify token caching:

```bash
python tests/manual_test_api_key_caching.py
```

Tests verify:
- Multiple API keys have separate caches
- API keys are hashed for security
- Specific API key cache can be cleared
- All caches can be cleared
- Token expiration works correctly
- `is_valid()` method works correctly

### Example Usage Script
Run the example to see API key usage in action:

```bash
python examples/api_key_usage.py
```

Examples demonstrate:
- Using default API key from environment
- Using explicit API key parameter
- Multiple API keys with token caching
- Creating resources with explicit API key

## Migration Guide

### For Existing Code

**No changes required!** The implementation is backward compatible:

```python
# Old code (still works)
result = await list_inventories(client=wxgov_client)

# New code (with explicit API key)
result = await list_inventories(client=wxgov_client, api_key="custom-key")
```

### For New Code

**Recommended pattern:**

```python
# Pass API key as parameter when available
api_key = get_api_key_from_user()  # Your logic here

result = await tool_function(
    client=wxgov_client,
    # ... other parameters ...
    api_key=api_key  # Explicit API key
)
```

## Benefits

1. **Multi-User Support**: Different users can use different API keys
2. **Performance**: Token caching reduces IAM API calls
3. **Security**: API keys are hashed, not stored in plain text
4. **Flexibility**: API key can be provided per-request or use default
5. **Backward Compatible**: Existing code continues to work
6. **Automatic**: Token refresh happens automatically when needed

## Configuration

### Environment Variables

```bash
# Default API key (used when no explicit API key provided)
export WXGOV_API_KEY="your-default-api-key"

# Optional: Additional API keys for testing
export WXGOV_API_KEY_2="another-api-key"
```

### Token Cache Settings

Configure in `config/environments.yaml`:

```yaml
# Token refresh buffer (seconds before expiry to refresh)
token_refresh_buffer_seconds: 300

# HTTP client settings
request_timeout_seconds: 30
max_retries: 3
```

## Architecture

```
┌─────────────────┐
│   Tool Function │
│  (e.g., list_   │
│   inventories)  │
└────────┬────────┘
         │ api_key parameter
         ▼
┌─────────────────┐
│  WxGovClient    │
│  (_make_request)│
└────────┬────────┘
         │ api_key parameter
         ▼
┌─────────────────┐
│   IAMClient     │
│ (get_access_    │
│     token)      │
└────────┬────────┘
         │ api_key as cache key
         ▼
┌─────────────────┐
│  TokenCache     │
│  (per-API-key   │
│    caching)     │
└─────────────────┘
```

## Summary

The implementation provides:
- ✅ API key parameter support in all functions
- ✅ Per-API-key token caching
- ✅ Automatic token refresh
- ✅ Secure API key storage (hashed)
- ✅ Backward compatibility
- ✅ Multi-user support
- ✅ Comprehensive testing
- ✅ Example usage code

All functions now support the `api_key` parameter, and tokens are automatically cached based on the API key used, improving performance and enabling multi-user scenarios.