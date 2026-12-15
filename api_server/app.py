"""
Main entry point for the Flask API server.

This module initializes and runs the Flask development server,
defines API endpoints, and serves the web GUI. It uses the enhanced
Orchestrator which integrates with a single IDE to generate a complete
codebase rather than text files.

Note: This is version 3 of the application with enhanced IDE integration.

To run the server (from the repository root; app.py imports the api_server
package, so running it inside api_server/ as a plain script fails):
python3 -m api_server.app

Environment variables (can be set in .env file):
- FLASK_ENV: Set to "development" for development mode
- LLM_PROVIDER: Set to "gemini", "ollama", or "openai" (default: "gemini")
- PROJECT_ROOT: Set to the root directory for the generated project (default: "generated_project")
- Plus provider-specific variables (see llm_service.py)
"""

import os
import json
import logging
import tempfile
import zipfile
from flask import Flask, request, jsonify, render_template, send_from_directory, send_file, redirect
from flask_cors import CORS

# Load environment variables from .env file
from api_server import load_env
load_env.load_dotenv()

from api_server.orchestrator import Orchestrator, AGENT_LLM_CONFIG, get_llm_config_for_agent, save_agent_llm_config
from api_server.vscode_integration import VSCodeIntegration
from api_server.shared_memory import memory

# --- Common logger setup (shared across the app) ---
from logging.handlers import RotatingFileHandler
import logging

LOG_FILE = 'agenteam.log'
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 10

_common_logger = None

def get_common_logger():
    global _common_logger
    if _common_logger is None:
        _common_logger = logging.getLogger("agenteam")
        _common_logger.setLevel(logging.DEBUG)
        handler = RotatingFileHandler(LOG_FILE, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        if not _common_logger.hasHandlers():
            _common_logger.addHandler(handler)
    return _common_logger

logger = get_common_logger()
# --- End common logger setup ---

# Initialize Flask app
app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)  # Enable CORS for all routes

# Get LLM provider from environment variable or use default
llm_provider = os.environ.get("LLM_PROVIDER", "gemini")
logger.info(f"Using LLM provider: {llm_provider}")

# Get project root from environment variable or use default
project_root = os.environ.get("PROJECT_ROOT", "generated_project")
logger.info(f"Using project root: {project_root}")

# Check if VSCode integration is enabled
use_vscode_env = os.environ.get("USE_VSCODE", "false")
use_vscode = use_vscode_env.lower() == "true" or use_vscode_env == "1" or use_vscode_env == "yes"
code_server_url = os.environ.get("CODE_SERVER_URL", "http://localhost:9090")
code_server_port = os.environ.get("CODE_SERVER_PORT", "9090")
logger.info(f"VSCode integration: {'enabled' if use_vscode else 'disabled'} (value: {use_vscode_env})")
if use_vscode:
    logger.info(f"Code server URL: {code_server_url}, Port: {code_server_port}")

# Create orchestrator
orchestrator = Orchestrator(llm_provider=llm_provider, project_root=project_root, use_vscode=use_vscode)

@app.route('/')
def index():
    """Serve the main HTML page."""
    return render_template('index.html')

@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files."""
    return send_from_directory('static', path)

@app.route('/api/project/state', methods=['GET'])
def get_project_state():
    """
    API endpoint to get the current state of the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "initial_request": "...",
            "pm_questions": [...],
            "user_answers": "...",
            "pm_structured_requirements": "...",
            "architect_output": "...",
            "tasks": [...],
            "project_structure": {...}
        }
    }
    """
    try:
        state = orchestrator.get_project_state()
        
        return jsonify({
            "success": True,
            "data": state
        }), 200
    
    except Exception as e:
        logger.error(f"Error in get_project_state: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/init', methods=['POST'])
def init_project():
    """
    API endpoint to initialize a new project.
    
    Expects JSON with:
    {
        "initial_request": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "questions": [...]
        }
    }
    """
    try:
        data = request.json
        initial_request = data.get('initial_request', '')
        
        if not initial_request:
            return jsonify({
                "success": False,
                "error": "Missing initial_request in request body"
            }), 400
        
        # Initialize the project
        result = orchestrator.init_project(initial_request)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in init_project: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/process_answers', methods=['POST'])
def process_answers():
    """
    API endpoint to process user answers to PM questions.
    
    Expects JSON with:
    {
        "user_answers": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "structured_requirements": "..."
        }
    }
    """
    try:
        data = request.json
        user_answers = data.get('user_answers', '')
        
        if not user_answers:
            return jsonify({
                "success": False,
                "error": "Missing user_answers in request body"
            }), 400
        
        # Process the answers
        result = orchestrator.process_pm_clarifications(user_answers)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in process_answers: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/file', methods=['GET'])
def get_file():
    """
    API endpoint to get a file from the IDE.
    
    Expects query parameter:
    file_path: The path to the file
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "file_path": "...",
            "content": "...",
            "last_modified": "..."
        }
    }
    """
    try:
        file_path = request.args.get('file_path')
        
        if not file_path:
            return jsonify({
                "success": False,
                "error": "Missing file_path query parameter"
            }), 400
        
        # Get the file
        result = orchestrator.get_file(file_path)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in get_file: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/file', methods=['POST'])
def create_file():
    """
    API endpoint to create a file in the IDE.
    
    Expects JSON with:
    {
        "file_path": "...",
        "content": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "file_path": "...",
            "content": "...",
            "last_modified": "..."
        }
    }
    """
    try:
        data = request.json
        file_path = data.get('file_path')
        content = data.get('content')
        
        if not file_path or content is None:
            return jsonify({
                "success": False,
                "error": "Missing file_path or content in request body"
            }), 400
        
        # Create the file
        result = orchestrator.create_file(file_path, content)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in create_file: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/file', methods=['PUT'])
def update_file():
    """
    API endpoint to update a file in the IDE.
    
    Expects JSON with:
    {
        "file_path": "...",
        "content": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "file_path": "...",
            "content": "...",
            "last_modified": "..."
        }
    }
    """
    try:
        data = request.json
        file_path = data.get('file_path')
        content = data.get('content')
        
        if not file_path or content is None:
            return jsonify({
                "success": False,
                "error": "Missing file_path or content in request body"
            }), 400
        
        # Update the file
        result = orchestrator.update_file(file_path, content)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in update_file: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/file', methods=['DELETE'])
def delete_file():
    """
    API endpoint to delete a file from the IDE.
    
    Expects JSON with:
    {
        "file_path": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "message": "File deleted successfully"
    }
    """
    try:
        data = request.json
        file_path = data.get('file_path')
        
        if not file_path:
            return jsonify({
                "success": False,
                "error": "Missing file_path in request body"
            }), 400
        
        # Delete the file
        orchestrator.delete_file(file_path)
        
        return jsonify({
            "success": True,
            "message": "File deleted successfully"
        }), 200
    
    except Exception as e:
        logger.error(f"Error in delete_file: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/download', methods=['GET'])
def download_project():
    """
    API endpoint to download the generated project.
    
    Returns:
        A ZIP file containing the generated project
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Create a ZIP archive
        zip_path = ide.create_zip_archive()
        
        # Send the ZIP file
        return send_file(
            zip_path,
            as_attachment=True,
            download_name=os.path.basename(zip_path),
            mimetype='application/zip'
        )
    
    except Exception as e:
        logger.error(f"Error in download_project: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/report', methods=['GET'])
def download_report():
    """
    API endpoint to download the project report.
    
    Returns:
        A ZIP file containing the project report
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Get the project state
        project_state = orchestrator.get_project_state()
        
        # Create a report archive
        if hasattr(ide, 'create_report_archive'):
            zip_path = ide.create_report_archive(project_state)
        else:
            # Fallback for IDE integration without report generation
            temp_dir = tempfile.mkdtemp()
            report_path = os.path.join(temp_dir, "project_report.json")
            
            with open(report_path, "w", encoding="utf-8") as f:
                json.dump(project_state, f, indent=2)
            
            zip_path = os.path.join(temp_dir, "project_report.zip")
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(report_path, os.path.basename(report_path))
        
        # Send the ZIP file
        return send_file(
            zip_path,
            as_attachment=True,
            download_name="project_report.zip",
            mimetype='application/zip'
        )
    
    except Exception as e:
        logger.error(f"Error in download_report: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/code/analyze', methods=['GET'])
def analyze_code():
    """
    API endpoint to analyze the code in the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "files": {...},
            "summary": {...}
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Analyze the code
        analysis_results = ide.analyze_code()
        
        return jsonify({
            "success": True,
            "data": analysis_results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in analyze_code: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/code/lint', methods=['POST'])
def lint_code():
    """
    API endpoint to lint the code in the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "files": {...},
            "summary": {...}
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Lint the code
        lint_results = ide.lint_code()
        
        return jsonify({
            "success": True,
            "data": lint_results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in lint_code: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/dependencies/analyze', methods=['GET'])
def analyze_dependencies():
    """
    API endpoint to analyze the dependencies in the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "python": {...},
            "javascript": {...},
            "html": {...}
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Analyze the dependencies
        dependency_results = ide.analyze_dependencies()
        
        return jsonify({
            "success": True,
            "data": dependency_results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in analyze_dependencies: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/dependencies/generate', methods=['POST'])
def generate_package_files():
    """
    API endpoint to generate package configuration files for the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "requirements.txt": "...",
            "package.json": "..."
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Generate package files
        package_files = ide.generate_package_files()
        
        return jsonify({
            "success": True,
            "data": package_files
        }), 200
    
    except Exception as e:
        logger.error(f"Error in generate_package_files: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/dependencies/install', methods=['POST'])
def install_dependencies():
    """
    API endpoint to install the dependencies for the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "success": true,
            "installed": [...],
            "errors": [...]
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Install dependencies
        install_results = ide.install_dependencies()
        
        return jsonify({
            "success": True,
            "data": install_results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in install_dependencies: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/tests/generate', methods=['POST'])
def generate_tests():
    """
    API endpoint to generate tests for the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "tests/test_module.py": "...",
            "frontend/src/component.test.js": "..."
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Generate tests
        test_files = ide.generate_tests()
        
        return jsonify({
            "success": True,
            "data": test_files
        }), 200
    
    except Exception as e:
        logger.error(f"Error in generate_tests: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/tests/run', methods=['POST'])
def run_tests():
    """
    API endpoint to run the tests for the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "success": true,
            "python_tests": {...},
            "javascript_tests": {...}
        }
    }
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Run tests
        test_results = ide.run_tests()
        
        return jsonify({
            "success": True,
            "data": test_results
        }), 200
    
    except Exception as e:
        logger.error(f"Error in run_tests: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/zip', methods=['GET'])
def create_zip_archive():
    """
    API endpoint to create a ZIP archive of the project.
    
    Returns:
        A ZIP file containing the generated project
    """
    try:
        # Get the IDE instance from the orchestrator
        ide = orchestrator.ide
        
        # Create a ZIP archive
        zip_path = ide.create_zip_archive()
        
        # Send the ZIP file
        return send_file(
            zip_path,
            as_attachment=True,
            download_name=os.path.basename(zip_path),
            mimetype='application/zip'
        )
    
    except Exception as e:
        logger.error(f"Error in create_zip_archive: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/vscode/url', methods=['GET'])
def get_vscode_url():
    """
    API endpoint to get the URL of the VSCode instance.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "url": "http://localhost:8080"
        }
    }
    """
    try:
        if not orchestrator.use_vscode:
            return jsonify({
                "success": False,
                "error": "VSCode integration is not enabled"
            }), 400
        
        return jsonify({
            "success": True,
            "data": {
                "url": orchestrator.vscode_url
            }
        }), 200
    
    except Exception as e:
        logger.error(f"Error in get_vscode_url: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/vscode', methods=['GET'])
def redirect_to_vscode():
    """
    Redirect to the VSCode instance.
    """
    try:
        if not orchestrator.use_vscode:
            return jsonify({
                "success": False,
                "error": "VSCode integration is not enabled"
            }), 400
        
        return redirect(orchestrator.vscode_url)
    
    except Exception as e:
        logger.error(f"Error in redirect_to_vscode: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/vscode/command', methods=['POST'])
def execute_vscode_command():
    """
    API endpoint to execute a command in the VSCode terminal.
    
    Expects JSON with:
    {
        "command": "..."
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "command": "...",
            "exit_code": 0,
            "stdout": "...",
            "stderr": "..."
        }
    }
    """
    try:
        if not orchestrator.use_vscode:
            return jsonify({
                "success": False,
                "error": "VSCode integration is not enabled"
            }), 400
        
        data = request.json
        command = data.get('command')
        
        if not command:
            return jsonify({
                "success": False,
                "error": "Missing command in request body"
            }), 400
        
        # Execute the command
        result = orchestrator.ide.execute_command(command)
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in execute_vscode_command: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/vscode/git/init', methods=['POST'])
def init_git_repo():
    """
    API endpoint to initialize a Git repository in the project directory.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "message": "Git repository initialized successfully"
        }
    }
    """
    try:
        if not orchestrator.use_vscode:
            return jsonify({
                "success": False,
                "error": "VSCode integration is not enabled"
            }), 400
        
        # Initialize the git repository
        result = orchestrator.ide.init_git_repo()
        
        if "error" in result:
            return jsonify({
                "success": False,
                "error": result["error"]
            }), 500
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    
    except Exception as e:
        logger.error(f"Error in init_git_repo: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/llm-config', methods=['GET'])
def get_llm_config():
    """Get the current per-agent LLM config."""
    return jsonify({"success": True, "config": AGENT_LLM_CONFIG})

@app.route('/api/llm-config', methods=['POST'])
def set_llm_config():
    """Set the per-agent LLM config (overwrites the current config)."""
    data = request.get_json()
    config = data.get('config')
    if not isinstance(config, dict):
        return jsonify({"success": False, "error": "Invalid config format"}), 400
    AGENT_LLM_CONFIG.clear()
    AGENT_LLM_CONFIG.update(config)
    memory.set_data('AGENT_LLM_CONFIG', AGENT_LLM_CONFIG)
    save_agent_llm_config()
    return jsonify({"success": True, "config": AGENT_LLM_CONFIG})

@app.route('/api/reset', methods=['POST'])
def reset_project():
    """
    API endpoint to reset the project state.
    
    Returns JSON with:
    {
        "success": true,
        "message": "Project state reset successfully"
    }
    """
    try:
        memory.clear_data()
        
        # Create a new orchestrator
        global orchestrator
        orchestrator = Orchestrator(llm_provider=llm_provider, project_root=project_root, use_vscode=use_vscode)
        
        return jsonify({
            "success": True,
            "message": "Project state reset successfully"
        }), 200
    
    except Exception as e:
        logger.error(f"Error in reset_project: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

if __name__ == '__main__':
    # Get the LLM provider from user input if not set in environment
    if not os.environ.get("LLM_PROVIDER"):
        print("Select LLM provider:")
        print("1. Gemini (default)")
        print("2. Ollama")
        print("3. OpenAI")
        choice = input("Enter choice (1-3): ").strip() or "1"
        
        if choice == "2":
            llm_provider = "ollama"
        elif choice == "3":
            llm_provider = "openai"
        else:
            llm_provider = "gemini"
    
    # Ask about VSCode integration if not set in environment
    if not os.environ.get("USE_VSCODE"):
        print("\nEnable VSCode integration? (requires code-server to be installed)")
        print("1. No (default)")
        print("2. Yes")
        choice = input("Enter choice (1-2): ").strip() or "1"
        
        if choice == "2":
            use_vscode = True
            os.environ["USE_VSCODE"] = "true"
        else:
            use_vscode = False
            os.environ["USE_VSCODE"] = "false"
    
    # Create a new orchestrator with the selected provider and VSCode setting
    orchestrator = Orchestrator(llm_provider=llm_provider, project_root=project_root, use_vscode=use_vscode)
    
    # Start the server
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"Starting server on {host}:{port}")
    
    # Print VSCode URL if enabled
    if use_vscode:
        logger.info(f"VSCode URL: {orchestrator.vscode_url}")
        logger.info(f"Access VSCode directly at: http://localhost:{port}/vscode")
    
    app.run(host=host, port=port, debug=True)