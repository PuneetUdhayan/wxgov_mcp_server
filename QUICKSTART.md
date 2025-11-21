# Quick Start Guide - watsonx.governance MCP Server (v0.2.0)

Get up and running with the modernized FastMCP server in 5 minutes!

## 🚀 Installation

### 1. Clone and Install
```bash
git clone <repository-url>
cd wxgov_mcp_server
pip install -e .
```

### 2. Configure Environment
```bash
cp .env.example .env
```

Edit `.env`:
```env
WXGOV_ENVIRONMENT=production
WXGOV_PROD_API_KEY=your_ibm_cloud_api_key_here
```

## 🎯 Quick Test

### Option 1: MCP Inspector (Recommended)
```bash
uv run mcp dev main.py
```

This opens an interactive inspector where you can:
- ✅ Test all tools
- ✅ Query resources
- ✅ See structured outputs
- ✅ Debug in real-time

### Option 2: Direct Execution
```bash
python main.py
```

## 🔧 Claude Desktop Integration

### Automatic Installation
```bash
uv run mcp install main.py --name "watsonx.governance" \
  -v WXGOV_ENVIRONMENT=production \
  -v WXGOV_PROD_API_KEY=your_api_key_here
```

### Manual Configuration
Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "wxgov": {
      "command": "python",
      "args": ["/absolute/path/to/wxgov_mcp_server/main.py"],
      "env": {
        "WXGOV_ENVIRONMENT": "production",
        "WXGOV_PROD_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

Restart Claude Desktop.

## 📦 Available Tools

### 1. create_model_entry
Create an AI use case:
```json
{
  "name": "Customer Churn Prediction",
  "description": "ML model to predict customer churn",
  "catalog_id": "your-catalog-id",
  "risk_level": "medium",
  "tags": ["churn", "ml"]
}
```

### 2. create_external_model
Register an external model:
```json
{
  "name": "Fraud Detection v1.2",
  "description": "XGBoost fraud detection model",
  "catalog_id": "your-catalog-id",
  "model_type": "classification",
  "external_model_provider": "AWS SageMaker",
  "algorithm": "xgboost"
}
```

### 3. associate_workspaces_to_use_case
Link workspaces to use case:
```json
{
  "ai_usecase_id": "usecase-id",
  "inventory_id": "catalog-id",
  "workspaces": [
    {
      "id": "project-id",
      "type": "project",
      "name": "Dev Project"
    }
  ],
  "phase_name": "Develop"
}
```

### 4. track_model
Track model to use case:
```json
{
  "inventory_id": "catalog-id",
  "asset_id": "model-id",
  "usecase_inventory_id": "catalog-id",
  "usecase_id": "usecase-id",
  "version_number": "1.0.0",
  "approach_id": "approach-001",
  "phase": "Develop"
}
```

## 🔍 New Resources (v0.2.0)

Query server information:

### config://environments
Get environment configuration:
```
Current environment, API URLs, settings
```

### config://status
Get server health status:
```
Server status, authentication status, available tools
```

## 💡 Example Usage in Claude

**You:** "Create a model entry for a customer churn prediction use case in catalog abc-123"

**Claude:** Uses `create_model_entry` tool with structured output showing:
- ✅ Asset ID
- ✅ Status
- ✅ Environment
- ✅ All metadata

## 🆕 What's New in v0.2.0?

### FastMCP Framework
- ✅ Modern architecture with lifespan management
- ✅ Context injection for tools
- ✅ Structured Pydantic outputs
- ✅ Resource endpoints for introspection

### Better Developer Experience
- ✅ Type-safe dependencies
- ✅ Automatic client initialization
- ✅ Progress reporting
- ✅ Cleaner error handling

### Backward Compatible
- ✅ All tools work the same
- ✅ Same parameters
- ✅ Same functionality

## 🐛 Troubleshooting

### Authentication Error
```
❌ IAM authentication failed
```
**Solution:** Check your API key in `.env`

### Catalog Not Found
```
❌ API Error 404: Not Found
```
**Solution:** Verify catalog ID exists and you have access

### Import Error
```
ModuleNotFoundError: No module named 'mcp'
```
**Solution:** Run `pip install -e .`

## 📚 Learn More

- **Full Documentation**: See [README.md](README.md)
- **Migration Guide**: See [MIGRATION.md](MIGRATION.md)
- **Examples**: See [examples/fastmcp_usage.py](examples/fastmcp_usage.py)
- **Summary**: See [MODERNIZATION_SUMMARY.md](MODERNIZATION_SUMMARY.md)

## 🎓 Next Steps

1. ✅ Test tools with your catalog
2. ✅ Explore resource endpoints
3. ✅ Check structured outputs
4. ✅ Integrate with your workflow

## 💬 Support

- **Issues**: Open on GitHub
- **Questions**: Check documentation
- **Examples**: See examples directory

---

**Ready to go! Start using watsonx.governance with AI assistants! 🚀**