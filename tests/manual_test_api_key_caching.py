"""Manual test for API key parameter and token caching functionality."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.token_cache import TokenCache


async def test_token_cache():
    """Test TokenCache with multiple API keys."""
    print("Testing TokenCache with multiple API keys...")
    
    cache = TokenCache()
    
    api_key1 = "test-api-key-1"
    api_key2 = "test-api-key-2"
    token1 = "token-for-key-1"
    token2 = "token-for-key-2"
    
    # Test 1: Set tokens for different API keys
    print("\n1. Setting tokens for different API keys...")
    await cache.set_token(api_key1, token1, 3600)
    await cache.set_token(api_key2, token2, 3600)
    
    # Test 2: Verify each API key gets its own token
    print("2. Verifying each API key gets its own token...")
    cached_token1 = await cache.get_token(api_key1)
    cached_token2 = await cache.get_token(api_key2)
    
    assert cached_token1 == token1, f"Expected {token1}, got {cached_token1}"
    assert cached_token2 == token2, f"Expected {token2}, got {cached_token2}"
    assert cached_token1 != cached_token2, "Tokens should be different"
    print("   ✓ Each API key has its own token")
    
    # Test 3: Verify API keys are hashed (not stored directly)
    print("3. Verifying API keys are hashed for security...")
    assert api_key1 not in cache._tokens, "API key should not be stored directly"
    assert api_key2 not in cache._tokens, "API key should not be stored directly"
    print("   ✓ API keys are hashed, not stored directly")
    
    # Test 4: Clear specific API key
    print("4. Testing clear for specific API key...")
    await cache.clear(api_key1)
    assert await cache.get_token(api_key1) is None, "Token should be cleared"
    assert await cache.get_token(api_key2) == token2, "Other token should remain"
    print("   ✓ Specific API key cleared successfully")
    
    # Test 5: Clear all API keys
    print("5. Testing clear all API keys...")
    await cache.set_token(api_key1, token1, 3600)  # Re-add token1
    await cache.clear()  # Clear all
    assert await cache.get_token(api_key1) is None, "All tokens should be cleared"
    assert await cache.get_token(api_key2) is None, "All tokens should be cleared"
    print("   ✓ All tokens cleared successfully")
    
    # Test 6: Token expiration
    print("6. Testing token expiration...")
    cache_short = TokenCache(refresh_buffer_seconds=0)
    await cache_short.set_token(api_key1, token1, 1)  # 1 second expiry
    
    # Token should be available immediately
    assert await cache_short.get_token(api_key1) == token1, "Token should be available"
    print("   ✓ Token available immediately after setting")
    
    # Wait for expiration
    print("   Waiting for token to expire (1.1 seconds)...")
    await asyncio.sleep(1.1)
    
    # Token should be expired
    expired_token = await cache_short.get_token(api_key1)
    assert expired_token is None, f"Token should be expired, got {expired_token}"
    print("   ✓ Token expired as expected")
    
    # Test 7: Verify is_valid method
    print("7. Testing is_valid method...")
    await cache.set_token(api_key1, token1, 3600)
    assert cache.is_valid(api_key1) is True, "Token should be valid"
    assert cache.is_valid(api_key2) is False, "Token should be invalid (cleared)"
    print("   ✓ is_valid method works correctly")
    
    print("\n✅ All tests passed!")


async def main():
    """Run all tests."""
    try:
        await test_token_cache()
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
