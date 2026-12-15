# Codebase Structure: Multi-Agent AI Orchestration System

This document provides an overview of the main components and structure of the codebase for the Multi-Agent AI Orchestration System. The system is designed to orchestrate multiple AI agents for software project planning and code generation, with advanced IDE-like integration and support for multiple LLM providers.

---

## Top-Level Files & Directories

- `README.md` — Main project documentation and getting started guide
- `docs/README_IDE_INTEGRATION.md` — Details on the enhanced IDE integration
- `docs/ENHANCEMENTS_SUMMARY.md` — Summary of advanced features and enhancements
- `docs/VSCODE_INTEGRATION.md` — Documentation for VSCode/code-server integration
- `run.sh` — Shell script to run the application
- `agenteam.log` — Rotating log file for the application
- `archive/`, `backup/`, `projects/`, `ollama/`, `prompts/` — Supporting directories for archived code, backups, generated projects, Ollama models, and prompt templates

---

## `api_server/` — Main Backend Application

- `app.py` — Flask API server, routes, and main entry point
- `orchestrator.py` — Core orchestration logic, agent workflow, task management, and IDE integration
- `llm_service.py` — Abstraction layer for calling different LLM providers (Gemini, OpenAI, Ollama)
- `shared_memory.py` — Shared in-memory (or optionally distributed) state for agent communication
- `agent_prompts.py` — Prompt templates for each agent role
- `agent_permissions.py` — Agent permission management
- `code_generator.py` — Code generation logic, parsing LLM output, and file creation
- `code_analyzer.py` — Static code analysis and linting
- `package_manager.py` — Dependency detection and package file generation
- `test_generator.py` — Test file generation and test execution
- `ide_integration.py` — Main IDE-like file/project management and code analysis
- `vscode_integration.py` — VSCode/code-server integration for browser-based editing
- `load_env.py` — Helper for loading environment variables
- `requirements.txt` — Python dependencies
- `templates/index.html` — Main web UI HTML
- `static/script.js` — Frontend JavaScript (UI logic, API calls)
- `static/style.css` — Frontend CSS styles

---

## Key Architectural Flow

1. **User Interaction (Frontend)**
    - User submits project requests and answers via the web UI (`index.html`, `script.js`).
    - User can edit per-agent LLM config and interact with the codebase via the GUI.

2. **API Server (Flask, `app.py`)**
    - Receives requests from the frontend and routes them to the orchestrator and other modules.
    - Exposes endpoints for project management, file operations, code analysis, dependency management, testing, and VSCode integration.

3. **Orchestration (`orchestrator.py`)**
    - Manages the workflow between agents (PM, System Architect, Backend/Frontend Developer, UI/UX Designer).
    - Handles task creation, dependency resolution, and agent delegation.
    - Integrates with the IDE layer for real file/project management.
    - Supports per-agent LLM provider/model selection (editable via GUI, persisted in `agent_llm_config.json`).

4. **LLM Service (`llm_service.py`)**
    - Abstracts calls to different LLM providers (Gemini, OpenAI, Ollama).
    - Handles model selection, error handling, and logging.

5. **IDE/Code Management**
    - `ide_integration.py`: Main file/project management, code analysis, package management, and test generation.
    - `vscode_integration.py`: Optional VSCode/code-server integration for browser-based editing and terminal access.
    - `code_generator.py`: Parses LLM output and creates/updates files in the project structure.
    - `code_analyzer.py`, `package_manager.py`, `test_generator.py`: Code quality, dependency, and testing utilities.

6. **Shared State (`shared_memory.py`)**
    - Provides a shared memory layer for agent communication (in-memory or via openmemory-mcp for distributed setups).

7. **Logging**
    - All modules use a unified rotating logger (`agenteam.log`).

---

## Project/Generated Code Structure

- `projects/` — Contains generated projects, each with its own directory and codebase
    - `generated_project/` (default)
        - `backend/`, `frontend/`, `design/`, `tests/`, etc.
        - `README.md`, `requirements.txt`, `project_metadata.json`, etc.

---

## Extensibility & Customization

- Add new agent roles by updating `agent_prompts.py`, `orchestrator.py`, and LLM config.
- Add new LLM providers by extending `llm_service.py`.
- Enhance IDE features by extending `ide_integration.py` and `vscode_integration.py`.
- Customize prompts, workflows, and UI via the respective files in `api_server/` and `templates/`/`static/`.

---

For more details, see the main `README.md`, `docs/README_IDE_INTEGRATION.md`, and `docs/ENHANCEMENTS_SUMMARY.md` files.
