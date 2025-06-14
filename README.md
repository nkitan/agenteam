# Multi-Agent AI Orchestration System

A Flask-based API server with a web GUI client that orchestrates interactions between AI agents for software development planning and implementation. The system uses an IDE-like approach to generate a complete codebase rather than just text files.

## Features

- Web-based GUI for user interaction
- Project Manager (PM) AI Agent for requirement gathering
- System Architect (SA) AI Agent for system design
- Backend Developer AI Agent for backend code implementation
- UI/UX Designer AI Agent for design specifications
- Frontend Developer AI Agent for frontend code implementation
- Integration with multiple LLM providers:
  - Google Gemini
  - Ollama (local)
  - OpenAI
- Dependency tracking between agents
- IDE-like code generation and management
- Code analysis and linting
- Package management
- Test generation and execution
- Project export and ZIP archive creation
- VSCode integration via code-server
- Git repository initialization and management
- Terminal command execution
- Separate project report generation

## Getting Started

### Prerequisites

- Python 3.7+
- pip (Python package manager)
- code-server (optional, for VSCode integration)
  - Install with: `npm install -g code-server`

### Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd <repository-directory>
```

2. Install the required packages:
```bash
cd api_server
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.sample .env
```

4. Edit the `.env` file with your API keys and configuration:
```bash
# For Google Gemini
GEMINI_API_KEY=your_gemini_api_key_here

# For OpenAI
OPENAI_API_KEY=your_openai_api_key_here

# Choose your default provider
LLM_PROVIDER=gemini  # Options: gemini, ollama, openai

# Enable VSCode integration (requires code-server)
USE_VSCODE=false  # Options: true, false

# VSCode integration settings (if enabled)
CODE_SERVER_URL=http://localhost:8080
CODE_SERVER_PASSWORD=your_password_here
```

### Running the Application

1. Start the Flask server:
```bash
cd api_server
python app.py
```

2. If you haven't set the environment variables, you'll be prompted to:
   - Select an LLM provider
   - Enable or disable VSCode integration

3. Open your web browser and navigate to:
```
http://localhost:5000
```

4. If VSCode integration is enabled, you can access the VSCode interface at:
```
http://localhost:5000/vscode
```

## Usage

1. Enter your initial project request in the text area.
2. Click "Start Project Definition" to generate PM questions.
3. Answer the PM's questions in the text area.
4. Click "Submit Answers to PM" to generate the System Architect's design.
5. View the design output and dependencies.
6. Explore the generated codebase using the file browser.
7. Analyze code quality, manage dependencies, and run tests using the provided tools.
8. If VSCode integration is enabled:
   - Open the VSCode interface to edit the code directly
   - Use the terminal to run commands
   - Initialize a Git repository and manage version control
9. Download options:
   - Download the complete project as a ZIP file
   - Download the project report separately
10. Use the "Start New Project" button to reset and start over.

## Project Structure

- `api_server/`: Contains the Flask API server and web GUI client
  - `app.py`: Main Flask application with API endpoints
  - `orchestrator.py`: Core orchestration logic
  - `ide_integration.py`: IDE integration for code management
  - `code_generator.py`: Code generation from LLM outputs
  - `code_analyzer.py`: Code analysis and linting
  - `package_manager.py`: Dependency management
  - `test_generator.py`: Test generation and execution
  - `llm_service.py`: LLM API integration
  - `shared_memory.py`: In-memory data storage
  - `agent_prompts.py`: Prompt templates for AI agents
  - `templates/index.html`: Main HTML page
  - `static/script.js`: Frontend JavaScript
  - `static/style.css`: CSS styles
  - `load_env.py`: Helper module to load environment variables
  - `.env.sample`: Sample environment variables file
- `README_IDE_INTEGRATION.md`: Documentation for the IDE integration
- `ENHANCEMENTS_SUMMARY.md`: Summary of enhanced features

## Environment Variables

You can configure the application using environment variables in the `.env` file:

- `FLASK_ENV`: Set to "development" for development mode
- `FLASK_DEBUG`: Set to "1" to enable debug mode
- `LLM_PROVIDER`: Set to "gemini", "ollama", or "openai"
- `PROJECT_ROOT`: Set to the root directory for the generated project (default: "generated_project")
- `HOST`: Host to bind the server to (default: "0.0.0.0")
- `PORT`: Port to run the server on (default: 5000)
- `USE_VSCODE`: Set to "true" to enable VSCode integration (default: "false")

Provider-specific variables:
- `GEMINI_API_KEY`: Your Google Gemini API key
- `GEMINI_MODEL_NAME`: Gemini model to use (default: "gemini-2.0-flash")
- `OLLAMA_BASE_URL`: URL for Ollama (default: "http://localhost:11434")
- `OLLAMA_MODEL_NAME`: Ollama model to use (default: "llama2")
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL_NAME`: OpenAI model to use (default: "gpt-4")

VSCode integration variables:
- `CODE_SERVER_URL`: URL for the code-server instance (default: "http://localhost:8080")
- `CODE_SERVER_PASSWORD`: Password for the code-server instance

## API Endpoints

The application provides the following API endpoints:

### Project Management
- `GET /api/project/state`: Get the current state of the project
- `POST /api/project/init`: Initialize a new project
- `POST /api/project/process_answers`: Process user answers to PM questions
- `GET /api/project/download`: Download the generated project as a ZIP file
- `GET /api/project/report`: Download the project report as a ZIP file
- `GET /api/project/zip`: Create and download a ZIP archive of the project
- `POST /api/reset`: Reset the project state

### File Operations
- `GET /api/file?file_path=<path>`: Get a file from the IDE
- `POST /api/file`: Create a file in the IDE
- `PUT /api/file`: Update a file in the IDE
- `DELETE /api/file`: Delete a file from the IDE

### Code Analysis
- `GET /api/code/analyze`: Analyze the code in the project
- `POST /api/code/lint`: Lint the code in the project

### Dependency Management
- `GET /api/dependencies/analyze`: Analyze the dependencies in the project
- `POST /api/dependencies/generate`: Generate package configuration files
- `POST /api/dependencies/install`: Install the dependencies for the project

### Testing
- `POST /api/tests/generate`: Generate tests for the project
- `POST /api/tests/run`: Run the tests for the project

### VSCode Integration
- `GET /api/vscode/url`: Get the URL of the VSCode instance
- `GET /vscode`: Redirect to the VSCode instance
- `POST /api/vscode/command`: Execute a command in the VSCode terminal
- `POST /api/vscode/git/init`: Initialize a Git repository in the project directory