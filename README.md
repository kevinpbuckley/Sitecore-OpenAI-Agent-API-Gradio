# 🤖 Sitecore Agent API Test Gradio

An intelligent AI agent that provides a natural language interface to the Sitecore Agent API. Built with LangChain and OpenAI GPT-5, this agent demonstrates how to create powerful agentic workflows for content management systems.

## ✨ Features

- 🤖 **Intelligent Agent** - Uses OpenAI GPT-5-mini for fast, cost-efficient agentic operations
- 🔧 **Auto-Generated Tools** - Dynamically creates 39+ tools from Sitecore's OpenAPI specification
- � **Natural Language Interface** - Manage Sitecore through conversational commands
- 🔐 **Secure Authentication** - OAuth2 JWT authentication with automatic token refresh
- 🌐 **Web UI** - Modern Gradio interface with auto-initialization
- 📊 **Full API Coverage** - Sites, Pages, Content, Components, Assets, Environments, Personalization, Jobs
- � **Spec Auto-Update** - Optional automatic downloading of the latest OpenAPI spec
- 🟢 **Status Indicators** - Visual feedback on agent readiness

## 🎯 What It Does

Instead of manually calling REST APIs, simply tell the agent what you want:

- **"List all pages in the solterra site"**
- **"Create a new article about pizza"**
- **"Search for components with 'hero' in the name"**
- **"Upload an image and add it to the homepage"**
- **"Show me all available templates"**

The agent understands your intent, determines which API operations to call, handles authentication, and returns results in natural language.

## �️ Technology Stack

- **LangChain** - Agent framework with ReAct pattern and tool calling
- **OpenAI GPT-5-mini** - Fast, efficient language model optimized for agentic tasks
- **Gradio** - Modern web interface for chat interaction
- **Sitecore Agent API** - REST API for content management operations
- **Pydantic** - Type-safe parameter schemas dynamically generated from OpenAPI spec

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Copy example environment file
copy .env.example .env

# Edit .env with your credentials (see SETUP.md for details)
```

### 2. Install & Run
```bash
# Install dependencies
pip install -r requirements.txt

# Run the agent
python main.py
```

### 3. Use the Interface
- Open http://localhost:7860 in your browser
- Look for the 🟢 green status light
- Start chatting with your Sitecore content!

## 📋 Requirements

- Python 3.8+
- OpenAI API key (GPT-5, GPT-4o, or GPT-4-turbo access)
- Sitecore Cloud Portal OAuth credentials
- Active Sitecore instance with Agent API access

## 🔧 Configuration

### Required Environment Variables
```bash
OPENAI_API_KEY=your-openai-api-key
SITECORE_CLIENT_ID=your-client-id
SITECORE_CLIENT_SECRET=your-client-secret
```

### Optional Configuration
```bash
# Auto-update OpenAPI spec from Sitecore on startup
SITECORE_AUTO_UPDATE_SPEC=false

# OpenAI Model (default: gpt-5-mini)
# Options: gpt-5, gpt-5-mini, gpt-5-nano, gpt-4o, gpt-4o-mini
OPENAI_MODEL=gpt-5-mini

# Default site name for operations
SITECORE_DEFAULT_SITE=your-site-name

# Job ID for tracking agent operations
SITECORE_JOB_ID=my-agent-session
```

See `.env.example` for all available options.

## 💬 Example Commands

Try these natural language commands:

- "List all sites available"
- "Show me pages on the main website"
- "Create a new page called 'About Us'"
- "Search for images in the media library"
- "Add a hero component to the homepage"
- "What content types are available?"

## 🏗️ Architecture

The agent uses a sophisticated workflow powered by LangChain's ReAct pattern:

```
┌─────────────────────┐    ┌──────────────────────┐    ┌─────────────────────┐
│   Gradio Web UI     │    │   Sitecore Agent     │    │  Sitecore Agent API │
│                     │    │                      │    │                     │
│  - Chat Interface   │───▶│ - GPT-5-mini         │───▶│ - 39 Endpoints      │
│  - Auto-init        │    │ - LangChain ReAct    │    │ - OAuth JWT Auth    │
│  - Status Lights    │    │ - Tool Calling       │    │ - Content Mgmt      │
│  - Real-time        │    │ - OpenAPI Parser     │    │ - Page Operations   │
└─────────────────────┘    └──────────────────────┘    └─────────────────────┘
                                      │
                                      ▼
                           ┌──────────────────────┐
                           │  OpenAPI Spec        │
                           │                      │
                           │ - Auto-download      │
                           │ - Cached locally     │
                           │ - 39 operations      │
                           │ - Pydantic schemas   │
                           └──────────────────────┘
```

**Key Components:**
1. **OpenAPI Parser** - Automatically generates tools from the Sitecore OpenAPI spec
2. **LangChain Agent** - Uses ReAct pattern for reasoning and tool selection
3. **Auth Manager** - Handles OAuth JWT tokens with automatic refresh
4. **Tool Generator** - Creates Pydantic-validated tools from API schemas

## 📁 Project Structure

```
├── main.py                 # Entry point with CLI modes (gradio/cli/test)
├── sitecore_agent.py       # Main agent orchestrator with LangChain
├── spec_based_tools.py     # Dynamic tool generation from OpenAPI spec
├── gradio_interface.py     # Web UI with auto-initialization
├── requirements.txt        # Python dependencies
├── index.json             # Bundled Sitecore OpenAPI specification
├── .env.example           # Environment variable template
├── .gitignore             # Git exclusions
└── README.md              # This file
```

## 🚀 How It Works

1. **Spec Loading** - Loads Sitecore OpenAPI spec (bundled or auto-downloaded)
2. **Tool Generation** - Dynamically creates 39+ LangChain tools from the spec
3. **Parameter Extraction** - Extracts path, query, and body parameters from schemas
4. **Type Safety** - Generates Pydantic models for each tool's parameters
5. **Authentication** - Manages OAuth JWT tokens with automatic refresh
6. **Agent Execution** - LangChain ReAct agent selects and executes appropriate tools
7. **Response Formatting** - Returns results in natural language

## 🎓 Key Implementation Details

### Dynamic Tool Generation
Instead of hand-coding 39+ tools, the agent:
- Parses the OpenAPI spec at runtime
- Extracts operation metadata (path, method, parameters)
- Generates Pydantic models for type safety
- Creates LangChain-compatible tools automatically

### Authentication
- OAuth2 client credentials flow
- Automatic token refresh before expiration
- Injected into every API request via headers

### Agent Pattern
Uses LangChain's **ReAct (Reasoning + Acting)** pattern:
1. **Reason** - Analyze user intent and available tools
2. **Act** - Execute selected tool with proper parameters
3. **Observe** - Process API response
4. **Repeat** - Continue until task is complete

## 🔒 Security

- Environment variables for secure credential storage
- OAuth authentication with Sitecore
- No credentials stored in code
- Local-only operation (no external data sharing)

## 🤝 Contributing

This is a sample implementation demonstrating Sitecore Agent API integration with OpenAI and LangChain. Feel free to:

- Fork and customize for your needs
- Add enhanced error handling
- Implement additional features (streaming, memory, etc.)
- Extend with custom tools beyond the API spec
- Improve the UI/UX

## 📚 Learn More

### Sitecore Resources
- [Sitecore Agent API Documentation](https://api-docs.sitecore.com/ai-capabilities/agent-api/)
- [Agent API Authorization Guide](https://api-docs.sitecore.com/ai-capabilities/agent-api/section/authorization/register-an-oauth-app-for-the-agent-api)
- [OpenAPI Spec (Latest)](https://api-docs.sitecore.com/_spec/ai-capabilities/agent-api/index.json?download)
- [Marketer MCP Server](https://doc.sitecore.com/xmc/en/users/xm-cloud/marketer-mcp.html)

### AI/ML Resources
- [OpenAI Platform Documentation](https://platform.openai.com/docs)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

### UI Resources
- [Gradio Documentation](https://gradio.app/docs/)

## 🔧 Development Tips

### Testing Individual Operations
```bash
# Run in test mode
python main.py --mode test
```

### CLI Mode
```bash
# Interactive command-line interface
python main.py --mode cli
```

### Debug Logging
Set in your `.env`:
```bash
LOG_LEVEL=DEBUG
```

### Updating the Spec
Enable auto-update in `.env`:
```bash
SITECORE_AUTO_UPDATE_SPEC=true
```

Or manually download:
```bash
curl -o index.json "https://api-docs.sitecore.com/_spec/ai-capabilities/agent-api/index.json?download"
```

## 📄 License

Sample code for educational and demonstration purposes.

## 🆘 Support

For setup help:
- Check `.env.example` for configuration options
- Look for 🟢/🔴 status lights in the web interface
- Enable `LOG_LEVEL=DEBUG` for detailed logging
- Review the OpenAPI spec at `index.json` for available operations

Common issues:
- **401 Unauthorized** - Check your `SITECORE_CLIENT_ID` and `SITECORE_CLIENT_SECRET`
- **404 Not Found** - Verify the resource path exists in your Sitecore instance
- **400 Bad Request** - Enable DEBUG logging to see request/response details

## 🔗 Links

- [Sitecore Agent API Documentation](https://api-docs.sitecore.com/ai-capabilities/agent-api/)
- [OpenAI Models Documentation](https://platform.openai.com/docs/models)
- [LangChain Documentation](https://python.langchain.com/)
- [Gradio Documentation](https://gradio.app/docs/)