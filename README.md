# Multi-Agent AI Orchestration System

A Flask-based API server with a web GUI client that orchestrates interactions between AI agents for software development planning.

## Features

- Web-based GUI for user interaction
- Project Manager (PM) AI Agent for requirement gathering
- System Architect (SA) AI Agent for system design
- Integration with multiple LLM providers:
  - Google Gemini
  - Ollama (local)
  - OpenAI
- Dependency tracking between agents

## Getting Started

### Prerequisites

- Python 3.7+
- pip (Python package manager)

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
```

### Running the Application

1. Start the Flask server:
```bash
cd api_server
python app.py
```

2. If you haven't set the `LLM_PROVIDER` environment variable, you'll be prompted to select a provider.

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

- `api_server/`: Contains the Flask API server and web GUI client
  - `app.py`: Main Flask application with API endpoints
  - `orchestrator.py`: Core orchestration logic
  - `llm_service.py`: LLM API integration
  - `shared_memory.py`: In-memory data storage
  - `agent_prompts.py`: Prompt templates for AI agents
  - `templates/index.html`: Main HTML page
  - `static/script.js`: Frontend JavaScript
  - `static/style.css`: CSS styles
  - `load_env.py`: Helper module to load environment variables
  - `.env.sample`: Sample environment variables file

## Environment Variables

You can configure the application using environment variables in the `.env` file:

- `FLASK_ENV`: Set to "development" for development mode
- `FLASK_DEBUG`: Set to "1" to enable debug mode
- `LLM_PROVIDER`: Set to "gemini", "ollama", or "openai"
- `HOST`: Host to bind the server to (default: "0.0.0.0")
- `PORT`: Port to run the server on (default: 5000)

Provider-specific variables:
- `GEMINI_API_KEY`: Your Google Gemini API key
- `GEMINI_MODEL_NAME`: Gemini model to use (default: "gemini-pro")
- `OLLAMA_BASE_URL`: URL for Ollama (default: "http://localhost:11434")
- `OLLAMA_MODEL_NAME`: Ollama model to use (default: "llama2")
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL_NAME`: OpenAI model to use (default: "gpt-4")