"""Basic usage examples for watsonx.governance MCP server."""

import asyncio
import os

from src.auth.iam_client import IAMClient
from src.client.wxgov_client import WxGovClient
from src.config import get_config
from src.tools.external_model import create_external_model
from src.tools.model_entry import create_model_entry
from src.tools.tracking import track_model
from src.tools.workspace import associate_workspaces_to_use_case


async def example_create_model_entry():
    """Example: Create a model entry (AI use case)."""
    print("\n=== Example 1: Create Model Entry ===\n")
    
    # Initialize clients
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        # Create a model entry
        result = await create_model_entry(
            client=wxgov_client,
            name="Customer Churn Prediction Model",
            description="Machine learning model to predict customer churn risk based on usage patterns",
            catalog_id=os.getenv("CATALOG_ID", "your-catalog-id"),
            risk_level="medium",
            status="development",
            tags=["churn", "classification", "customer-analytics"]
        )
        
        print(f"✅ Success: {result['message']}")
        print(f"Asset ID: {result['result']['asset_id']}")
        print(f"Status: {result['result']['status']}")
        print(f"Risk Level: {result['result']['risk_level']}")
        
        return result['result']['asset_id']
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_create_external_model():
    """Example: Create an external model."""
    print("\n=== Example 2: Create External Model ===\n")
    
    # Initialize clients
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        # Create an external model
        result = await create_external_model(
            client=wxgov_client,
            name="Fraud Detection XGBoost v1.2",
            description="XGBoost model trained on historical transaction data for fraud detection",
            catalog_id=os.getenv("CATALOG_ID", "your-catalog-id"),
            model_type="classification",
            external_model_provider="AWS SageMaker",
            algorithm="xgboost",
            input_type="structured",
            deployment_details={
                "endpoint": "https://runtime.sagemaker.us-east-1.amazonaws.com/endpoints/fraud-detection-v1-2",
                "region": "us-east-1",
                "instance_type": "ml.m5.xlarge"
            },
            tags=["fraud", "xgboost", "sagemaker"]
        )
        
        print(f"✅ Success: {result['message']}")
        print(f"Asset ID: {result['result']['asset_id']}")
        print(f"Model Type: {result['result']['model_type']}")
        print(f"Provider: {result['result']['external_model_provider']}")
        
        return result['result']['asset_id']
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_associate_workspaces():
    """Example: Associate workspaces to a use case."""
    print("\n=== Example 3: Associate Workspaces ===\n")
    
    # Initialize clients
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        # Define workspaces
        workspaces = [
            {
                "id": os.getenv("DEV_PROJECT_ID", "dev-project-id"),
                "type": "project",
                "name": "Churn Model Development"
            },
            {
                "id": os.getenv("PROD_SPACE_ID", "prod-space-id"),
                "type": "space",
                "name": "Production Deployment Space"
            }
        ]
        
        # Associate workspaces
        result = await associate_workspaces_to_use_case(
            client=wxgov_client,
            ai_usecase_id=os.getenv("USECASE_ID", "your-usecase-id"),
            inventory_id=os.getenv("CATALOG_ID", "your-catalog-id"),
            workspaces=workspaces,
            phase_name="Develop"
        )
        
        print(f"✅ Success: {result['message']}")
        print(f"Workspaces Associated: {result['result']['workspaces_count']}")
        print(f"Phase: {result['result']['phase_name']}")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_track_model():
    """Example: Track a model to a use case."""
    print("\n=== Example 4: Track Model ===\n")
    
    # Initialize clients
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        # Track model
        result = await track_model(
            client=wxgov_client,
            inventory_id=os.getenv("CATALOG_ID", "your-catalog-id"),
            asset_id=os.getenv("MODEL_ASSET_ID", "your-model-asset-id"),
            usecase_inventory_id=os.getenv("CATALOG_ID", "your-catalog-id"),
            usecase_id=os.getenv("USECASE_ID", "your-usecase-id"),
            version_number="1.0.0",
            approach_id="approach-001",
            phase="Develop"
        )
        
        print(f"✅ Success: {result['message']}")
        print(f"Model: {result['result']['asset_id']}")
        print(f"Use Case: {result['result']['usecase_id']}")
        print(f"Version: {result['result']['version_number']}")
        print(f"Phase: {result['result']['phase']}")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def example_complete_workflow():
    """Example: Complete workflow from model entry to tracking."""
    print("\n=== Example 5: Complete Workflow ===\n")
    
    # Initialize clients
    config = get_config()
    iam_client = IAMClient(config)
    wxgov_client = WxGovClient(config, iam_client)
    
    try:
        catalog_id = os.getenv("CATALOG_ID", "your-catalog-id")
        
        # Step 1: Create model entry (use case)
        print("Step 1: Creating model entry...")
        model_entry_result = await create_model_entry(
            client=wxgov_client,
            name="Sentiment Analysis Model",
            description="NLP model for customer feedback sentiment analysis",
            catalog_id=catalog_id,
            risk_level="low",
            status="development",
            tags=["nlp", "sentiment", "customer-feedback"]
        )
        usecase_id = model_entry_result['result']['asset_id']
        print(f"✅ Model entry created: {usecase_id}")
        
        # Step 2: Create external model
        print("\nStep 2: Creating external model...")
        model_result = await create_external_model(
            client=wxgov_client,
            name="BERT Sentiment Classifier",
            description="Fine-tuned BERT model for sentiment classification",
            catalog_id=catalog_id,
            model_type="classification",
            external_model_provider="Hugging Face",
            algorithm="bert",
            input_type="text",
            tags=["bert", "nlp", "huggingface"]
        )
        model_asset_id = model_result['result']['asset_id']
        print(f"✅ External model created: {model_asset_id}")
        
        # Step 3: Associate workspaces
        print("\nStep 3: Associating workspaces...")
        workspaces = [
            {
                "id": os.getenv("DEV_PROJECT_ID", "dev-project-id"),
                "type": "project",
                "name": "NLP Development Project"
            }
        ]
        await associate_workspaces_to_use_case(
            client=wxgov_client,
            ai_usecase_id=usecase_id,
            inventory_id=catalog_id,
            workspaces=workspaces,
            phase_name="Develop"
        )
        print("✅ Workspaces associated")
        
        # Step 4: Track model to use case
        print("\nStep 4: Tracking model to use case...")
        await track_model(
            client=wxgov_client,
            inventory_id=catalog_id,
            asset_id=model_asset_id,
            usecase_inventory_id=catalog_id,
            usecase_id=usecase_id,
            version_number="1.0.0",
            approach_id="approach-001",
            phase="Develop"
        )
        print("✅ Model tracked to use case")
        
        print("\n🎉 Complete workflow finished successfully!")
        print(f"Use Case ID: {usecase_id}")
        print(f"Model Asset ID: {model_asset_id}")
        
    finally:
        await wxgov_client.close()
        await iam_client.close()


async def main():
    """Run all examples."""
    print("=" * 60)
    print("watsonx.governance MCP Server - Usage Examples")
    print("=" * 60)
    
    # Check required environment variables
    required_vars = ["CATALOG_ID"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"\n⚠️  Warning: Missing environment variables: {', '.join(missing_vars)}")
        print("Set these variables to run the examples with real data.")
        print("\nExample:")
        print("export CATALOG_ID=your-catalog-id")
        print("export DEV_PROJECT_ID=your-project-id")
        print("export PROD_SPACE_ID=your-space-id")
        print("\nProceeding with placeholder values...\n")
    
    try:
        # Run individual examples
        # await example_create_model_entry()
        # await example_create_external_model()
        # await example_associate_workspaces()
        # await example_track_model()
        
        # Run complete workflow
        await example_complete_workflow()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print(f"Type: {type(e).__name__}")


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
