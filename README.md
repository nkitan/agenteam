# Multi-Agent AI Orchestration System

A comprehensive Flask-based API server with a modern web GUI that orchestrates interactions between specialized AI agents for complete software development lifecycle management. The system uses an IDE-like approach to generate, manage, and analyze complete codebases rather than just text files.

## Features

### Core AI Agents
- **Project Manager (PM)** - Requirement gathering and clarification
- **System Architect (SA)** - System design and architecture planning
- **Backend Developer** - Server-side code implementation
- **Frontend Developer** - Client-side code implementation  
- **UI/UX Designer** - Design specifications and mockups

### LLM Integration
- **Multi-Provider Support**: Google Gemini, Ollama (local), OpenAI
- **Per-Agent Configuration**: Customizable LLM provider and model per agent
- **Persistent Configuration**: Agent LLM settings survive restarts
- **Fallback Support**: Automatic fallback to alternative models on failures

### Development Environment
- **Web-based IDE**: Full-featured code editor with syntax highlighting
- **VSCode Integration**: Optional code-server integration for browser-based VSCode
- **Real-time Editing**: Live code editing with auto-save functionality
- **Multi-file Support**: Tabbed interface for multiple file editing

### Code Management
- **IDE-like Features**: Complete project structure management
- **Code Analysis**: Static analysis for Python, JavaScript, HTML, CSS
- **Code Linting**: Automatic code quality improvements
- **Dependency Management**: Automatic package detection and installation
- **Test Generation**: Automated test file creation and execution

### Project Features
- **Task Orchestration**: Advanced dependency tracking between agents
- **Project Export**: Complete project ZIP archives and reports
- **Git Integration**: Repository initialization and version control
- **Terminal Access**: Command execution and project management
- **File Operations**: Full CRUD operations on project files

## Getting Started

### Prerequisites

- **Python 3.7+** - Core runtime environment
- **pip** - Python package manager
- **Node.js & npm** (optional) - For JavaScript project dependencies
- **code-server** (optional) - For VSCode integration
  ```bash
  npm install -g code-server
  ```
- **Git** (optional) - For version control features

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nkitan/agenteam.git
   cd agenteam
   ```

2. **Install Python dependencies:**
   ```bash
   cd api_server
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.sample .env
   ```

4. **Edit the `.env` file with your API keys and preferences:**
   ```bash
   # LLM Provider Configuration
   GEMINI_API_KEY=your_gemini_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   LLM_PROVIDER=gemini  # Options: gemini, ollama, openai

   # VSCode Integration (optional)
   USE_VSCODE=false  # Set to true to enable
   CODE_SERVER_URL=http://localhost:9090
   CODE_SERVER_PASSWORD=your_password_here

   # Server Configuration
   HOST=0.0.0.0
   PORT=5000
   FLASK_ENV=development
   ```

### Running the Application

1. **Start the Flask server** (from the repository root — `app.py` imports
   the `api_server` package, so `python app.py` inside `api_server/` fails):
   ```bash
   python3 -m api_server.app
   # or simply:
   ./run.sh
   ```

2. **Access the web interface:**
   - Main application: `http://localhost:5000`
   - VSCode interface (if enabled): `http://localhost:5000/vscode`

3. **First-time setup:**
   - Configure LLM providers through the settings modal
   - Enable VSCode integration if desired
   - The system will prompt for any missing configurations

## Usage Guide

### Basic Workflow

1. **Project Initialization**
   - Enter your project idea in the main interface
   - Click "Start Project Definition" to begin agent orchestration

2. **Requirements Gathering**
   - The PM agent will generate clarifying questions
   - Provide detailed answers to refine requirements
   - Submit answers to proceed to system design

3. **Architecture & Development**
   - System Architect creates technical design and dependencies
   - Backend and Frontend developers generate implementation code
   - UI/UX Designer creates design specifications when needed

4. **Code Management**
   - View generated code in the integrated editor
   - Use VSCode integration for advanced editing
   - Analyze code quality and manage dependencies
   - Generate and run tests automatically

5. **Project Export**
   - Download complete projects as ZIP archives
   - Export detailed project reports
   - Initialize Git repositories for version control

### Advanced Features

#### Code Analysis & Quality
- **Static Analysis**: Automatic code quality assessment
- **Linting**: Code style and error fixing
- **Metrics**: Lines of code, complexity analysis
- **Multi-language Support**: Python, JavaScript, HTML, CSS

#### Dependency Management
- **Auto-detection**: Import scanning for dependencies
- **Package Files**: Automatic requirements.txt and package.json generation
- **Installation**: One-click dependency installation
- **Version Tracking**: Dependency version management

#### Testing Infrastructure
- **Test Generation**: Automated unit test creation
- **Test Execution**: Built-in test runner for Python and JavaScript
- **Results Reporting**: Detailed test pass/fail analytics
- **Coverage Analysis**: Test coverage metrics

#### VSCode Integration
- **Full IDE**: Complete VSCode experience in browser
- **Multi-tab Editing**: Professional development environment
- **Terminal Access**: Integrated command-line interface
- **Git Integration**: Full version control support
- **Extension Support**: VSCode marketplace compatibility

## Project Structure

```
agenteam/
├── api_server/                 # Main backend application
│   ├── app.py                 # Flask API server and main entry point
│   ├── orchestrator.py        # Core agent orchestration logic
│   ├── llm_service.py         # Multi-provider LLM integration
│   ├── shared_memory.py       # Shared state management
│   ├── agent_prompts.py       # Agent prompt templates
│   ├── agent_permissions.py   # Agent permission management
│   ├── agent_llm_config.json  # Per-agent LLM configuration
│   ├── code_generator.py      # Code generation from LLM outputs
│   ├── code_analyzer.py       # Static code analysis and linting
│   ├── package_manager.py     # Dependency management
│   ├── test_generator.py      # Test generation and execution
│   ├── ide_integration.py     # IDE-like project management
│   ├── vscode_integration.py  # VSCode/code-server integration
│   ├── load_env.py           # Environment variable loader
│   ├── requirements.txt       # Python dependencies
│   ├── templates/
│   │   └── index.html        # Main web interface
│   └── static/
│       ├── script.js         # Frontend JavaScript
│       └── style.css         # CSS styles
├── projects/                  # Generated project storage
├── README.md                 # This documentation
├── docs/README_IDE_INTEGRATION.md # IDE integration details
├── docs/ENHANCEMENTS_SUMMARY.md   # Feature enhancement summary
├── docs/VSCODE_INTEGRATION.md     # VSCode integration guide
├── docs/CODEBASE_STRUCTURE.md     # Detailed architecture docs
├── docs/TODO.md                   # Development roadmap
└── run.sh                    # Quick start script
```

## Environment Variables

Configure the application using environment variables in the `.env` file:

### Core Configuration
- `FLASK_ENV` - Set to "development" for development mode
- `FLASK_DEBUG` - Set to "1" to enable debug mode
- `HOST` - Host to bind the server to (default: "0.0.0.0")
- `PORT` - Port to run the server on (default: 5000)
- `PROJECT_ROOT` - Root directory for generated projects (default: "generated_project")

### LLM Provider Settings
- `LLM_PROVIDER` - Default provider: "gemini", "ollama", or "openai"

#### Google Gemini
- `GEMINI_API_KEY` - Your Google Gemini API key
- `GEMINI_MODEL_NAME` - Model to use (default: "gemini-2.0-flash")

#### OpenAI
- `OPENAI_API_KEY` - Your OpenAI API key  
- `OPENAI_MODEL_NAME` - Model to use (default: "gpt-4")

#### Ollama (Local)
- `OLLAMA_BASE_URL` - Ollama server URL (default: "http://localhost:11434")
- `OLLAMA_MODEL_NAME` - Model to use (default: "llama2")

### VSCode Integration
- `USE_VSCODE` - Enable VSCode integration: "true" or "false"
- `CODE_SERVER_URL` - Code-server URL (default: "http://localhost:9090")
- `CODE_SERVER_PORT` - Code-server port (default: "9090")
- `CODE_SERVER_PASSWORD` - Password for code-server access

## API Reference

The system provides comprehensive REST API endpoints:

### Project Management
- `GET /api/project/state` - Get current project state and tasks
- `POST /api/project/init` - Initialize a new project with requirements
- `POST /api/project/process_answers` - Process PM clarifications and orchestrate agents
- `GET /api/project/download` - Download complete project as ZIP
- `GET /api/project/report` - Download detailed project report
- `POST /api/reset` - Reset project state for new development

### File Operations  
- `GET /api/file?file_path=<path>` - Retrieve file content and metadata
- `POST /api/file` - Create new file in project
- `PUT /api/file` - Update existing file content
- `DELETE /api/file` - Remove file from project

### Code Quality & Analysis
- `GET /api/code/analyze` - Analyze code quality and metrics
- `POST /api/code/lint` - Run linting and auto-fix issues

### Dependency Management
- `GET /api/dependencies/analyze` - Scan project dependencies
- `POST /api/dependencies/generate` - Create package configuration files
- `POST /api/dependencies/install` - Install project dependencies

### Testing & Quality Assurance
- `POST /api/tests/generate` - Generate unit tests for project
- `POST /api/tests/run` - Execute test suite and get results

### VSCode Integration
- `GET /api/vscode/url` - Get VSCode instance URL
- `GET /vscode` - Redirect to VSCode interface  
- `POST /api/vscode/command` - Execute terminal commands
- `POST /api/vscode/git/init` - Initialize Git repository

### Agent Configuration
- `GET /api/llm_config` - Get per-agent LLM configurations
- `POST /api/llm_config` - Update agent LLM settings

## Architecture Overview

### Multi-Agent Orchestration
The system coordinates specialized AI agents using a task-based dependency resolution system:

1. **Project Manager** generates requirements and clarifying questions
2. **System Architect** creates technical design from requirements  
3. **Backend/Frontend Developers** implement code from architecture
4. **UI/UX Designer** creates design specifications as needed
5. **Task Dependencies** ensure proper execution order and data flow

### LLM Integration Layer
- **Provider Abstraction** - Unified interface for multiple LLM services
- **Per-Agent Configuration** - Custom provider/model per agent role
- **Fallback Mechanisms** - Automatic failover for reliability
- **Token Management** - Efficient prompt optimization and token counting

### IDE Integration Engine
- **Real-time Code Management** - Live file system operations
- **Code Analysis Pipeline** - Static analysis, linting, and quality metrics
- **Dependency Resolution** - Automatic package detection and management
- **Test Automation** - Generation and execution of unit tests

## Development & Deployment

### Running in Development
```bash
# Standard development server (from the repository root)
python3 -m api_server.app

# With VSCode integration
USE_VSCODE=true python3 -m api_server.app

# Using the convenience script
./run.sh
```

### Production Considerations
- Configure reverse proxy (nginx/Apache) for static files
- Use production WSGI server (gunicorn/uwsgi)
- Set up SSL/TLS certificates for HTTPS
- Configure firewall rules for VSCode ports
- Implement rate limiting for API endpoints
- Set up monitoring and logging aggregation

### Extending the System
- **Custom Agents**: Add new agent types in `agent_prompts.py`
- **LLM Providers**: Extend `llm_service.py` for new providers
- **Code Analyzers**: Enhance `code_analyzer.py` for new languages
- **IDE Features**: Extend `ide_integration.py` for additional tools

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support & Documentation

- **Detailed Architecture**: See `docs/CODEBASE_STRUCTURE.md`
- **IDE Integration**: See `docs/README_IDE_INTEGRATION.md`  
- **VSCode Setup**: See `docs/VSCODE_INTEGRATION.md`
- **Feature Overview**: See `docs/ENHANCEMENTS_SUMMARY.md`
- **Development Roadmap**: See `docs/TODO.md`