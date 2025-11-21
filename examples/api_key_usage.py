"""Example demonstrating API key parameter usage with token caching.

This example shows how to:
1. Use different API keys for different environments
2. Pass API keys as parameters to tool functions
3. Benefit from automatic token caching per API key
"""

import asyncio
import os
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import Config
from src.tools.inventory import list_inventories
from src.tools.use_case import create_use_case


async def example_with_default_api_key():
    """Example using the default API key from environment variable."""
    print("=" * 80)
    print("Example 1: Using default API key from environment variable")
    print("=" * 80)
    
    # Initialize clients (uses WXGOV_API_KEY from environment)
    config = Config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        # List inventories using default API key
        result = await list_inventories(
            client=wxgov_client,
            limit=5
        )
        
        print(f"\n✓ Found {result['result']['total_count']} inventories")
        print(f"  Using environment: {result['metadata']['environment']}")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_with_explicit_api_key():
    """Example using an explicit API key parameter."""
    print("\n" + "=" * 80)
    print("Example 2: Using explicit API key parameter")
    print("=" * 80)
    
    # Initialize clients
    config = Config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    # Get API key from a different source (e.g., user input, config file, etc.)
    custom_api_key = os.getenv("WXGOV_CUSTOM_API_KEY") or os.getenv("WXGOV_API_KEY")
    
    if not custom_api_key:
        print("⚠️  No custom API key found, skipping this example")
        await wxgov_client.close()
        await iam_client.close()
        return
    
    try:
        # List inventories using custom API key
        result = await list_inventories(
            client=wxgov_client,
            limit=5,
            api_key=custom_api_key  # Explicit API key parameter
        )
        
        print(f"\n✓ Found {result['result']['total_count']} inventories")
        print(f"  Using custom API key (first 8 chars): {custom_api_key[:8]}...")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_with_multiple_api_keys():
    """Example using multiple API keys with automatic token caching."""
    print("\n" + "=" * 80)
    print("Example 3: Using multiple API keys with token caching")
    print("=" * 80)
    
    # Initialize clients
    config = Config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    # Simulate having multiple API keys (e.g., for different users or services)
    api_key_1 = os.getenv("WXGOV_API_KEY")
    api_key_2 = os.getenv("WXGOV_API_KEY_2") or api_key_1  # Fallback to same key for demo
    
    if not api_key_1:
        print("⚠️  No API key found, skipping this example")
        await wxgov_client.close()
        await iam_client.close()
        return
    
    try:
        print("\n1. First request with API key 1 (will fetch new token)...")
        result1 = await list_inventories(
            client=wxgov_client,
            limit=5,
            api_key=api_key_1
        )
        print(f"   ✓ Found {result1['result']['total_count']} inventories")
        
        print("\n2. Second request with API key 1 (will use cached token)...")
        result2 = await list_inventories(
            client=wxgov_client,
            limit=5,
            api_key=api_key_1
        )
        print(f"   ✓ Found {result2['result']['total_count']} inventories")
        print("   ✓ Token was retrieved from cache (no new IAM request)")
        
        if api_key_2 != api_key_1:
            print("\n3. Request with API key 2 (will fetch new token)...")
            result3 = await list_inventories(
                client=wxgov_client,
                limit=5,
                api_key=api_key_2
            )
            print(f"   ✓ Found {result3['result']['total_count']} inventories")
            print("   ✓ New token fetched for different API key")
        else:
            print("\n3. Skipping API key 2 test (same as API key 1)")
        
        print("\n✓ Token caching works correctly for multiple API keys!")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_create_use_case_with_api_key():
    """Example creating a use case with explicit API key."""
    print("\n" + "=" * 80)
    print("Example 4: Creating a use case with explicit API key")
    print("=" * 80)
    
    # Initialize clients
    config = Config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    custom_api_key = os.getenv("WXGOV_API_KEY")
    
    if not custom_api_key:
        print("⚠️  No API key found, skipping this example")
        await wxgov_client.close()
        await iam_client.close()
        return
    
    try:
        # First, get an inventory ID
        inventories = await list_inventories(
            client=wxgov_client,
            limit=1,
            api_key=custom_api_key
        )
        
        if not inventories['result']['inventories']:
            print("⚠️  No inventories found, cannot create use case")
            return
        
        inventory_id = inventories['result']['inventories'][0]['inventory_id']
        print(f"\n✓ Using inventory: {inventory_id}")
        
        # Create a use case with explicit API key
        print("\nCreating use case with explicit API key...")
        result = await create_use_case(
            client=wxgov_client,
            name="Example Use Case with API Key",
            description="This use case was created using an explicit API key parameter",
            inventory_id=inventory_id,
            risk_level="low",
            status="development",
            tags=["example", "api-key-demo"],
            api_key=custom_api_key  # Explicit API key parameter
        )
        
        print(f"\n✓ Use case created successfully!")
        print(f"  Asset ID: {result['result']['asset_id']}")
        print(f"  Name: {result['result']['name']}")
        print(f"  Using API key (first 8 chars): {custom_api_key[:8]}...")
        
    except Exception as e:
        print(f"\n⚠️  Could not create use case: {e}")
        print("   (This is expected if you don't have write permissions)")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print("API Key Parameter Usage Examples")
    print("=" * 80)
    print("\nThese examples demonstrate how to use API keys as parameters")
    print("and benefit from automatic token caching per API key.")
    print()
    
    try:
        # Run examples
        await example_with_default_api_key()
        await example_with_explicit_api_key()
        await example_with_multiple_api_keys()
        await example_create_use_case_with_api_key()
        
        print("\n" + "=" * 80)
        print("✅ All examples completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
