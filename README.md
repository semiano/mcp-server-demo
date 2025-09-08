# DSM-Firmenich MCP Server Solution Accelerator

Welcome to the **DSM-Firmenich MCP Server Solution Accelerator**. This project provides a complete Model Context Protocol (MCP) server implementation with Azure Container Apps deployment using Azure Developer CLI (`azd`).

## 🎯 What This Solution Provides

This solution accelerator creates a complete MCP server that:
- Implements a simple slogan creation tool: `dsm-firmenich = {word}`
- Runs as a containerized Python application
- Deploys to Azure Container Apps with full observability
- Uses Azure Developer CLI for one-command deployment
- Follows enterprise-ready architecture patterns

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   MCP Client    │───▶│  Container App   │───▶│  FastMCP Server │
│ (Copilot/Tools) │    │ (Azure hosting)  │    │ (Python Logic)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │ Azure Monitor    │
                       │ & App Insights   │
                       └──────────────────┘
```

## ⚙️ Prerequisites

Before you begin, ensure you have:

- **Visual Studio Code** installed ([link](https://code.visualstudio.com/download))
- **Python 3.11+** installed
- **Docker** installed ([link](http://aka.ms/azure-dev/docker-install))
- **Azure Developer CLI** installed ([link](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd))
- **Azure Subscription** (with payment method added)
- **GitHub account**

## 🚀 Quick Start

### 1. 🔐 Login to Azure

```bash
azd auth login
```

### 2. 📦 Deploy the Solution

```bash
azd up
```

**That's it!** You'll only be asked for:
- ✅ **Environment name** - A unique identifier for your deployment (e.g., "my-mcp-server")
- ✅ **Azure region** - Choose from available regions (e.g., "East US 2")

No other configuration needed! The `azd up` command will:
1. 🏗️ Provision all Azure resources automatically (Container Apps, Container Registry, Monitoring)
2. 🐳 Build and containerize your Python MCP server
3. 🚀 Deploy the container to Azure Container Apps
4. 📊 Configure networking and monitoring
5. 🔗 Provide your server endpoint URL

### 3. ✅ Test Your Deployment

After deployment completes, you'll see output similar to:
```
✅ Your application was provisioned and deployed to Azure
🔗 Container App Endpoint: https://slogan-mcp-python.kindwater-12345678.eastus.azurecontainerapps.io
```

Test the MCP endpoint:
```bash
curl https://your-app-url.azurecontainerapps.io/mcp
```

You should see: `{"jsonrpc":"2.0","error":{"code":-32000,"message":"Method not allowed."},"id":null}`

This confirms your MCP server is running correctly!

## 🔧 Local Development

### Run Locally

1. **Install dependencies:**
   ```bash
   pip install -e .
   ```

2. **Run the server:**
   ```bash
   python main.py
   ```

3. **Test locally:**
   ```bash
   curl http://localhost:3000/mcp
   ```

### Docker Development

1. **Build the container:**
   ```bash
   docker build -t mcp-aca .
   ```

2. **Run the container:**
   ```bash
   docker run -p 3000:3000 mcp-aca
   ```

## 🛠️ Using Your MCP Server

### In Visual Studio Code with GitHub Copilot

1. Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
2. Type `MCP` and select `MCP: Add Server...`
3. Select `HTTP (HTTP or Server-Sent Events)`
4. Enter your server URL: `https://your-app-url.azurecontainerapps.io/mcp`
5. Give it a name: `DSM-Firmenich Slogan Generator`
6. Save to User Settings

### In Microsoft Copilot Studio

1. Follow the [MCP connector setup guide](https://aka.ms/mcsmcp)
2. Use your deployed Azure Container App URL as the host
3. Create an agent that uses the slogan creation tool

## 📊 Monitoring & Observability

Your deployment includes:

- **Application Insights** for telemetry and performance monitoring
- **Log Analytics** for centralized logging
- **Azure Monitor** dashboards
- **Container Apps metrics** for scaling insights

Access monitoring in the Azure Portal:
1. Navigate to your Resource Group: `rg-{your-environment-name}`
2. Open Application Insights
3. View Live Metrics, Performance, and Logs

## 🔒 Security Features

This solution includes:

- **Managed Identity** for secure Azure resource access
- **Container Registry** with role-based access control
- **Network isolation** within Container Apps Environment
- **HTTPS-only** endpoints with built-in certificates

## 🧹 Cleanup

To remove all Azure resources:

```bash
azd down
```

Confirm with `y` when prompted. This will delete:
- Container Apps and Environment
- Container Registry
- Monitoring resources
- Resource Group

## 🏗️ Project Structure

```
mcp-aca/
├── main.py                 # MCP server implementation
├── pyproject.toml          # Python dependencies
├── Dockerfile             # Container configuration
├── azure.yaml             # Azure Developer CLI config
├── infra/                 # Infrastructure as Code
│   ├── main.bicep         # Main Bicep template
│   ├── resources.bicep    # Resource definitions
│   ├── abbreviations.json # Azure naming conventions
│   └── modules/
│       └── fetch-container-image.bicep
└── README.md              # This file
```

## 🎛️ Customization

### Adding New MCP Tools

Edit `main.py` to add more tools:

```python
@mcp.tool()
def another_tool(input: str) -> str:
    """Description of your new tool."""
    return f"Processed: {input}"
```

### Scaling Configuration

Modify `infra/resources.bicep` to adjust scaling:

```bicep
scaleMinReplicas: 1    # Minimum instances
scaleMaxReplicas: 10   # Maximum instances
```

### Resource Sizing

Adjust container resources in `infra/resources.bicep`:

```bicep
resources: {
  cpu: json('1.0')      # CPU cores
  memory: '2.0Gi'       # Memory allocation
}
```

## 🤝 Contributing

This solution accelerator welcomes contributions and suggestions. To contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions:

1. Check the [troubleshooting section](#troubleshooting) below
2. Review Azure Container Apps documentation
3. Open an issue in this repository

## 🔧 Troubleshooting

### Common Issues

**Deployment fails with authentication error:**
```bash
azd auth login
azd up
```

**Container fails to start:**
- Check logs in Azure Portal: Container Apps → Revision Management → Logs
- Verify Python dependencies in `pyproject.toml`

**MCP endpoint returns 404:**
- Ensure container is running: check Container Apps metrics
- Verify port configuration matches Dockerfile EXPOSE and azure.yaml

**Local development issues:**
```bash
# Reinstall dependencies
pip install --force-reinstall -e .

# Check Python version
python --version  # Should be 3.11+
```

## 📚 Learn More

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/introduction)
- [Azure Container Apps Documentation](https://docs.microsoft.com/azure/container-apps/)
- [Azure Developer CLI Documentation](https://docs.microsoft.com/azure/developer/azure-developer-cli/)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Built with ❤️ for the Azure community**
