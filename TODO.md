# TODO: Evolved Multi-Agent AI Orchestration System (Upgrade Prompt)

## I. Core Features (from upgrade.prompt)

- [x] **Web GUI**: User interacts via web GUI, which calls Flask API server.
- [x] **API Server**: Receives requests, orchestrates agents, manages tasks, and returns outputs.
- [x] **Project Manager (PM) Agent**: Generates clarifying questions and requirements.
- [x] **System Architect (SA) Agent**: Generates system design and parses dependencies.
- [x] **Backend Developer Agent**: Generates code from SA specs.
- [x] **UI/UX Designer Agent**: Generates design specs from requirements and SA overview.
- [x] **Active Dependency Resolution**: Orchestrator parses dependencies from SA output and creates new tasks for agents.
- [x] **Task State Management**: Each task has status (pending, processing, completed, error).
- [x] **Shared Memory**: Stores all artifacts (initial request, PM/SA outputs, code, design specs, task list).
- [x] **LLM Integration**: Calls Gemini, Ollama, or OpenAI via configurable service functions.
- [x] **Per-Agent LLM Config**: Provider/model selection per agent, editable via GUI, persisted to disk.
- [x] **Error Handling**: Robust error handling in LLM service and orchestrator; GUI displays errors.
- [x] **Frontend Task/Output Display**: GUI shows all agent outputs, code, design specs, and task statuses.
- [x] **Modular Codebase**: Python modules for orchestrator, LLM service, shared memory, prompts, etc.
- [x] **API Endpoints**: For project start, PM answers, LLM config, etc.
- [x] **Environment Variable Support**: For LLM API keys, model names, etc.
- [x] **Rotating Logger**: Unified logging with rotation.
- [x] **VSCode/code-server Integration**: Optional IDE integration for code generation.
- [x] **openmemory-mcp Support**: Optional distributed memory backend.
- [x] **Persistent LLM Config**: LLM config survives restarts (JSON file).

## II. Still Pending / Future Enhancements

- [ ] **Full SDLC Support**: Add more agents (e.g., Frontend Developer, Marketing, Sales) and support for the entire software lifecycle.
- [ ] **Parallel/Iterative Task Execution**: Support for parallel agent execution and iterative/looped workflows.
- [ ] **Advanced Dependency Graph**: More sophisticated dependency parsing and visualization.
- [ ] **Vector DB/Advanced Memory**: Integrate with vector DBs for richer context/memory.
- [ ] **User Authentication**: Add user accounts and project history.
- [ ] **Project Export/Import**: Allow users to download/upload full project archives.
- [ ] **Markdown Rendering**: Render Markdown in design specs on the frontend.
- [ ] **Persistent Task/Project Storage**: Store all project/task data in a database for multi-user support.
- [ ] **Agent Extensibility**: Plugin system for adding new agent types easily.
- [ ] **GUI Polish**: More advanced UI/UX, better error/status feedback, and real-time updates.
- [ ] **Automated Testing**: Add more tests and CI/CD integration.
- [ ] **Documentation**: Expand README and add usage/deployment docs.

## III. Immediate Next Steps

- [ ] Review and polish error handling and user feedback in the GUI.
- [ ] Add Markdown rendering for design specs in the frontend.
- [ ] Refactor code for even clearer modularity and extensibility.
- [ ] Document environment variables and setup in README.
- [ ] (Optional) Add support for more LLM providers/models.

---

*This TODO is based on the requirements and vision in `prompts/upgrade.prompt` and the current state of the codebase as of 2025-05-17.*
