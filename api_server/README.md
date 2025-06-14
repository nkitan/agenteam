# Multi-Agent AI Orchestration System

This is an MVP (Minimum Viable Product) implementation of a multi-agent AI orchestration system. The system consists of a Flask-based API server and a web-based GUI client that allows users to interact with AI agents for software development planning.

## Features

- Web-based GUI for user interaction
- Project Manager (PM) AI Agent for requirement gathering
- System Architect (SA) AI Agent for system design
- Integration with multiple LLM providers:
  - Google Gemini
  - Ollama (local)
  - OpenAI
- Dependency tracking between agents

## Prerequisites

- Python 3.7+
- Flask
- Required Python packages (see Installation)

## Installation

1. Clone the repository:
```
git clone <repository-url>
cd <repository-directory>
```

2. Install the required packages:
```
pip install flask flask-cors google-generativeai openai requests
```

3. Set up environment variables for your chosen LLM provider:

For Google Gemini:
```
export GEMINI_API_KEY=your_api_key
export GEMINI_MODEL_NAME=gemini-2.0-flash  # Optional, defaults to "gemini-2.0-flash"
```

For Ollama (local):
```
export OLLAMA_BASE_URL=http://localhost:11434  # Optional, defaults to "http://localhost:11434"
export OLLAMA_MODEL_NAME=llama2  # Optional, defaults to "llama2"
```

For OpenAI:
```
export OPENAI_API_KEY=your_api_key
export OPENAI_MODEL_NAME=gpt-4  # Optional, defaults to "gpt-4"
```

You can also set the default LLM provider:
```
export LLM_PROVIDER=gemini  # Options: "gemini", "ollama", "openai"
```

## Running the Application

1. Start the Flask server:
```
python app.py
```

2. If you haven't set the `LLM_PROVIDER` environment variable, you'll be prompted to select a provider:
```
Select LLM provider:
1. Google Gemini (default)
2. Ollama (local)
3. OpenAI
Enter choice (1-3) or press Enter for default:
```

3. Open your web browser and navigate to:
```
http://localhost:5000
```

## Usage

1. Enter your initial project request in the text area.
2. Click "Start Project Definition" to generate PM questions.
3. Answer the PM's questions in the text area.
4. Click "Submit Answers to PM" to generate the System Architect's design.
5. View the design output and dependencies.
6. Use the "Start New Project" button to reset and start over.

## Project Structure

- `app.py`: Main Flask application with API endpoints
- `orchestrator.py`: Core orchestration logic
- `llm_service.py`: LLM API integration
- `shared_memory.py`: In-memory data storage
- `agent_prompts.py`: Prompt templates for AI agents
- `templates/index.html`: Main HTML page
- `static/script.js`: Frontend JavaScript
- `static/style.css`: CSS styles

## API Endpoints

- `GET /`: Serves the main HTML page
- `POST /api/start_project`: Starts a new project with an initial request
- `POST /api/submit_answers`: Submits answers to the PM's questions
- `GET /api/project_state`: Gets the current state of the project
- `POST /api/reset`: Resets the project state

## Future Enhancements

- Additional specialized AI agents
- Complex workflow management
- Persistent storage
- Enhanced GUI features
- Task chaining and dependency resolution

## License

[MIT License](LICENSE)