"""
Main entry point for the Flask API server (Version 3).

This module initializes and runs the Flask development server,
defines API endpoints, and serves the web GUI. It uses the enhanced
OrchestratorV3 which integrates with a single IDE to generate a complete
codebase rather than text files.

To run the server:
python app_v3.py

Environment variables (can be set in .env file):
- FLASK_ENV: Set to "development" for development mode
- LLM_PROVIDER: Set to "gemini", "ollama", or "openai" (default: "gemini")
- PROJECT_ROOT: Set to the root directory for the generated project (default: "generated_project")
- Plus provider-specific variables (see llm_service.py)
"""

import os
import json
import logging
from flask import Flask, request, jsonify, render_template, send_from_directory, send_file
from flask_cors import CORS

# Load environment variables from .env file
from api_server import load_env
load_env.load_dotenv()

from api_server.orchestrator_v3 import OrchestratorV3
from api_server.shared_memory import memory

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Get LLM provider from environment variable or use default
llm_provider = os.environ.get("LLM_PROVIDER", "gemini")
logger.info(f"Using LLM provider: {llm_provider}")

# Get project root from environment variable or use default
project_root = os.environ.get("PROJECT_ROOT", "generated_project")
logger.info(f"Using project root: {project_root}")

# Create orchestrator
orchestrator = OrchestratorV3(llm_provider=llm_provider, project_root=project_root)

@app.route('/')
def index():
    """Serve the main HTML page."""
    return render_template('index.html')

@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files."""
    return send_from_directory('static', path)

@app.route('/api/start_project', methods=['POST'])
def start_project():
    """
    API endpoint to start a new project.
    
    Expects JSON with:
    {
        "initial_request": "Project description text"
    }
    
    Returns JSON with:
    {
        "success": true/false,
        "data": {
            "pm_questions": "Questions text"
        }
        OR
        "error": "Error message"
    }
    """
    try:
        data = request.json
        
        if not data or 'initial_request' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'initial_request' in request body"
            }), 400
        
        initial_request = data['initial_request']
        
        if not initial_request.strip():
            return jsonify({
                "success": False,
                "error": "Initial request cannot be empty"
            }), 400
        
        # Process the initial request
        result = orchestrator.initiate_project(initial_request)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
    
    except Exception as e:
        logger.error(f"Error in start_project: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/submit_answers', methods=['POST'])
def submit_answers():
    """
    API endpoint to submit answers to the PM's questions.
    
    Expects JSON with:
    {
        "user_answers": "User's answers text"
    }
    
    Returns JSON with:
    {
        "success": true/false,
        "data": {
            "tasks": [
                {
                    "id": "task_id",
                    "agent": "AgentName",
                    "status": "pending|processing|completed|error",
                    "description": "Task description",
                    "input_data": {...},
                    "output": "Agent output text",
                    "dependencies_from": "parent_task_id",
                    "generated_files": [...]
                },
                ...
            ],
            "project_structure": {...},
            "export_path": "path/to/exported/project"
        }
        OR
        "error": "Error message"
    }
    """
    try:
        data = request.json
        
        if not data or 'user_answers' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'user_answers' in request body"
            }), 400
        
        user_answers = data['user_answers']
        
        if not user_answers.strip():
            return jsonify({
                "success": False,
                "error": "User answers cannot be empty"
            }), 400
        
        # Get the initial request from shared memory
        initial_request = memory.get_data("initial_request") or ""
        
        # Process the user's answers
        result = orchestrator.process_pm_clarifications(user_answers, initial_request)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
    
    except Exception as e:
        logger.error(f"Error in submit_answers: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project_state', methods=['GET'])
def get_project_state():
    """
    API endpoint to get the current state of the project.
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "initial_request": "...",
            "pm_questions": "...",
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
            "metadata": {...},
            "content": "...",
            "history": [...]
        }
    }
    OR
    {
        "success": false,
        "error": "Error message"
    }
    """
    try:
        file_path = request.args.get('file_path')
        
        if not file_path:
            return jsonify({
                "success": False,
                "error": "Missing 'file_path' query parameter"
            }), 400
        
        result = orchestrator.get_file(file_path)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
    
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
        "file_path": "path/to/file",
        "content": "File content",
        "agent": "Agent creating the file"
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "file_metadata": {...}
        }
    }
    OR
    {
        "success": false,
        "error": "Error message"
    }
    """
    try:
        data = request.json
        
        if not data or 'file_path' not in data or 'content' not in data or 'agent' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'file_path', 'content', or 'agent' in request body"
            }), 400
        
        file_path = data['file_path']
        content = data['content']
        agent = data['agent']
        
        result = orchestrator.create_file(file_path, content, agent)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
    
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
        "file_path": "path/to/file",
        "content": "Updated file content",
        "agent": "Agent updating the file"
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "file_metadata": {...}
        }
    }
    OR
    {
        "success": false,
        "error": "Error message"
    }
    """
    try:
        data = request.json
        
        if not data or 'file_path' not in data or 'content' not in data or 'agent' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'file_path', 'content', or 'agent' in request body"
            }), 400
        
        file_path = data['file_path']
        content = data['content']
        agent = data['agent']
        
        result = orchestrator.update_file(file_path, content, agent)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
    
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
        "file_path": "path/to/file",
        "agent": "Agent deleting the file"
    }
    
    Returns JSON with:
    {
        "success": true,
        "data": {
            "message": "File deleted successfully"
        }
    }
    OR
    {
        "success": false,
        "error": "Error message"
    }
    """
    try:
        data = request.json
        
        if not data or 'file_path' not in data or 'agent' not in data:
            return jsonify({
                "success": False,
                "error": "Missing 'file_path' or 'agent' in request body"
            }), 400
        
        file_path = data['file_path']
        agent = data['agent']
        
        result = orchestrator.delete_file(file_path, agent)
        
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
    
    except Exception as e:
        logger.error(f"Error in delete_file: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/project/download', methods=['GET'])
def download_project():
    """
    API endpoint to download the generated project as a ZIP file.
    
    Returns:
        A ZIP file containing the generated project
    """
    try:
        import shutil
        import tempfile
        from datetime import datetime
        
        # Get the export path from shared memory
        export_path = memory.get_data("export_path")
        
        if not export_path or not os.path.exists(export_path):
            return jsonify({
                "success": False,
                "error": "Project has not been exported yet"
            }), 404
        
        # Create a temporary directory for the ZIP file
        temp_dir = tempfile.mkdtemp()
        
        # Create a ZIP file name with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"generated_project_{timestamp}.zip"
        zip_path = os.path.join(temp_dir, zip_filename)
        
        # Create the ZIP file
        shutil.make_archive(
            os.path.splitext(zip_path)[0],  # Remove .zip extension
            'zip',
            export_path
        )
        
        # Send the ZIP file
        return send_file(
            zip_path,
            as_attachment=True,
            download_name=zip_filename,
            mimetype='application/zip'
        )
    
    except Exception as e:
        logger.error(f"Error in download_project: {str(e)}", exc_info=True)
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
        orchestrator = OrchestratorV3(llm_provider=llm_provider, project_root=project_root)
        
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
        print("\nSelect LLM provider:")
        print("1. Google Gemini (default)")
        print("2. Ollama (local)")
        print("3. OpenAI")
        choice = input("Enter choice (1-3) or press Enter for default: ").strip()
        
        if choice == "2":
            llm_provider = "ollama"
        elif choice == "3":
            llm_provider = "openai"
        else:
            llm_provider = "gemini"
        
        # Update the orchestrator with the selected provider
        orchestrator = OrchestratorV3(llm_provider=llm_provider, project_root=project_root)
        logger.info(f"Using LLM provider: {llm_provider}")
    
    # Get host and port from environment variables or use defaults
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    
    # Run the Flask app
    logger.info(f"Starting server on {host}:{port}")
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1", host=host, port=port)