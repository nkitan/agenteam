"""
Main entry point for the Flask API server.

This module initializes and runs the Flask development server,
defines API endpoints, and serves the web GUI.

To run the server:
python app.py

Environment variables (can be set in .env file):
- FLASK_ENV: Set to "development" for development mode
- LLM_PROVIDER: Set to "gemini", "ollama", or "openai" (default: "gemini")
- Plus provider-specific variables (see llm_service.py)
"""

import os
import json
import logging
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# Load environment variables from .env file
import load_env
load_env.load_dotenv()

from orchestrator import Orchestrator
from shared_memory import memory

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Get LLM provider from environment variable or use default
llm_provider = os.environ.get("LLM_PROVIDER", "gemini")
logger.info(f"Using LLM provider: {llm_provider}")

# Create orchestrator
orchestrator = Orchestrator(llm_provider=llm_provider)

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
        result = orchestrator.process_initial_request(initial_request)
        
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
            "architect_output": "System Architect's design text",
            "dependencies": ["@AgentName - Dependency description", ...]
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
        
        # Process the user's answers
        result = orchestrator.process_user_answers(user_answers)
        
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
            "dependencies": [...]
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
        orchestrator = Orchestrator(llm_provider=llm_provider)
        logger.info(f"Using LLM provider: {llm_provider}")
    
    # Get host and port from environment variables or use defaults
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    
    # Run the Flask app
    logger.info(f"Starting server on {host}:{port}")
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1", host=host, port=port)