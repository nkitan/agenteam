"""
This module provides a service for LLM API calls.

It supports multiple LLM providers:
- Google Gemini
- Ollama (local)
- OpenAI

To use this module, you need to install the required packages:
pip install google-generativeai ollama openai

And set up the appropriate environment variables:
- GEMINI_API_KEY, GEMINI_MODEL_NAME (default: "gemini-pro")
- OLLAMA_BASE_URL (default: "http://localhost:11434"), OLLAMA_MODEL_NAME (default: "llama2")
- OPENAI_API_KEY, OPENAI_MODEL_NAME (default: "gpt-4")
"""

import os
import json
import logging
import requests
from typing import Dict, Any, Optional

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

# Default model names
DEFAULT_GEMINI_MODEL = "gemini-pro"
DEFAULT_OLLAMA_MODEL = "llama2"
DEFAULT_OPENAI_MODEL = "gpt-4"

# Default Ollama URL
DEFAULT_OLLAMA_URL = "http://localhost:11434"

def call_llm(provider: str, prompt_text: str, agent_stage_hint: str, model: Optional[str] = None) -> Dict[str, Any]:
    """
    Call an LLM service with the given prompt.
    
    Args:
        provider (str): The LLM provider to use ("gemini", "ollama", or "openai")
        prompt_text (str): The prompt to send to the LLM
        agent_stage_hint (str): Hint about which agent/stage is making the call
        model (Optional[str], optional): The model to use for the LLM provider. If None, use default or env.
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    logger.info(f"LLM call: provider={provider}, agent_stage={agent_stage_hint}, model={model}")
    
    # For debugging purposes, let's create a mock response if no API keys are set
    if (provider.lower() == "gemini" and not os.environ.get("GEMINI_API_KEY")) or \
       (provider.lower() == "openai" and not os.environ.get("OPENAI_API_KEY")):
        logger.warning(f"No API key found for {provider}. Using mock response for {agent_stage_hint}")
        return _get_mock_response(agent_stage_hint)
    
    try:
        if provider.lower() == "gemini":
            result = _call_gemini(prompt_text, model)
        elif provider.lower() == "ollama":
            result = _call_ollama(prompt_text, model)
        elif provider.lower() == "openai":
            result = _call_openai(prompt_text, model)
        else:
            return {"success": False, "error": f"Unknown provider: {provider}"}
        
        # Log the result
        if result.get("success", False):
            logger.info(f"LLM call successful for {agent_stage_hint}")
            logger.debug(f"Response: {result.get('data', '')[:100]}...")
        else:
            logger.error(f"LLM call failed for {agent_stage_hint}: {result.get('error', 'Unknown error')}")
            
        return result
    except Exception as e:
        logger.error(f"Error calling LLM: {str(e)}", exc_info=True)
        return {"success": False, "error": f"Error calling LLM: {str(e)}"}

def _call_gemini(prompt_text: str, model: Optional[str] = None) -> Dict[str, Any]:
    """
    Call the Google Gemini API.
    
    Args:
        prompt_text (str): The prompt to send to Gemini
        model (Optional[str], optional): The Gemini model to use
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        import google.generativeai as genai
        
        # Get API key and model name from environment variables or argument
        api_key = os.environ.get("GEMINI_API_KEY")
        model_name = model or os.environ.get("GEMINI_MODEL_NAME", DEFAULT_GEMINI_MODEL)
        
        if not api_key:
            return {"success": False, "error": "GEMINI_API_KEY environment variable not set"}
        
        # Configure the Gemini API
        genai.configure(api_key=api_key)
        
        # Get the model
        model_obj = genai.GenerativeModel(model_name)
        
        # Generate content
        response = model_obj.generate_content(prompt_text)
        
        # Extract the text from the response
        return {"success": True, "data": response.text}
    
    except ImportError:
        return {
            "success": False, 
            "error": "Google Generative AI package not installed. Run: pip install google-generativeai"
        }
    except Exception as e:
        return {"success": False, "error": f"Error calling Gemini API: {str(e)}"}

def _call_ollama(prompt_text: str, model: Optional[str] = None) -> Dict[str, Any]:
    """
    Call the Ollama API.
    
    Args:
        prompt_text (str): The prompt to send to Ollama
        model (Optional[str], optional): The Ollama model to use
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        # Get base URL and model name from environment variables or argument
        base_url = os.environ.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
        model_name = model or os.environ.get("OLLAMA_MODEL_NAME", DEFAULT_OLLAMA_MODEL)
        
        # Construct the API endpoint
        api_url = f"{base_url}/api/generate"
        
        # Prepare the request payload
        payload = {
            "model": model_name,
            "prompt": prompt_text,
            "stream": False
        }
        
        # Make the API call
        response = requests.post(api_url, json=payload)
        
        # Check if the request was successful
        if response.status_code == 200:
            response_json = response.json()
            return {"success": True, "data": response_json.get("response", "")}
        else:
            return {
                "success": False, 
                "error": f"Ollama API error: {response.status_code} - {response.text}"
            }
    
    except requests.exceptions.ConnectionError:
        return {
            "success": False, 
            "error": f"Could not connect to Ollama at {os.environ.get('OLLAMA_BASE_URL', DEFAULT_OLLAMA_URL)}. Is Ollama running?"
        }
    except Exception as e:
        return {"success": False, "error": f"Error calling Ollama API: {str(e)}"}

def _get_mock_response(agent_stage_hint: str) -> Dict[str, Any]:
    """
    Generate a mock response for testing when no API keys are available.
    
    Args:
        agent_stage_hint (str): The agent/stage making the call
        
    Returns:
        dict: A dictionary with "success" (bool) and "data" (str)
    """
    mock_responses = {
        "pm_stage_1": [
            "1. What is the primary purpose of this application?",
            "2. Who are the target users?",
            "3. What are the key features you want to include?",
            "4. Do you have any specific design preferences or requirements?",
            "5. What is your timeline for this project?",
            "6. Are there any specific technologies you want to use or avoid?",
            "7. Do you need authentication and user management?",
            "8. What kind of data will the application store and process?",
            "9. Are there any specific security requirements?",
            "10. Do you need integration with any third-party services?"
        ],
        "pm_stage_2": """
# Project Requirements Document

## Project Overview
This project aims to create a web application that allows users to manage their tasks and projects efficiently.

## Functional Requirements
1. User authentication and authorization
2. Task creation, editing, and deletion
3. Project management with task grouping
4. Task prioritization and categorization
5. Due date tracking and reminders
6. Search and filter functionality
7. User profile management

## Technical Requirements
1. Responsive web design for desktop and mobile
2. RESTful API for backend services
3. Database for storing user and task data
4. Secure authentication using JWT
5. Real-time updates for collaborative features

## Non-Functional Requirements
1. Performance: Page load time under 2 seconds
2. Security: Data encryption and secure API endpoints
3. Scalability: Support for up to 10,000 concurrent users
4. Reliability: 99.9% uptime
5. Usability: Intuitive interface with minimal learning curve
        """,
        "system_architect": """
# System Architecture Design

## Architecture Overview
The application will follow a modern three-tier architecture:
1. Frontend: React.js with Redux for state management
2. Backend: Node.js with Express.js
3. Database: MongoDB for flexible data storage

## Component Breakdown
1. **Frontend Components**
   - Authentication Module
   - Dashboard Component
   - Task Management Module
   - Project Management Module
   - User Profile Component
   - Notification System

2. **Backend Services**
   - Authentication Service
   - User Service
   - Task Service
   - Project Service
   - Notification Service

3. **Database Schema**
   - Users Collection
   - Tasks Collection
   - Projects Collection
   - Notifications Collection

## API Endpoints
1. `/api/auth` - Authentication endpoints
2. `/api/users` - User management
3. `/api/tasks` - Task CRUD operations
4. `/api/projects` - Project management
5. `/api/notifications` - Notification handling

## Dependencies
- Frontend: React, Redux, Material-UI, Axios
- Backend: Node.js, Express, Mongoose, JWT
- Database: MongoDB
- DevOps: Docker, GitHub Actions

## Deployment Strategy
The application will be containerized using Docker and deployed on a cloud platform like AWS or Heroku.
        """,
        "pm_stage_3": """
# Task Delegation Plan

## Backend Development Tasks
1. Set up Node.js project structure
2. Implement user authentication API
3. Create task management API endpoints
4. Develop project management services
5. Implement notification system
6. Set up database connections and models
7. Create API documentation

## Frontend Development Tasks
1. Set up React project structure
2. Implement authentication UI
3. Create dashboard layout
4. Develop task management components
5. Build project management interface
6. Implement user profile page
7. Create notification components
8. Set up state management with Redux

## Testing Tasks
1. Write unit tests for backend services
2. Create integration tests for API endpoints
3. Implement frontend component tests
4. Perform end-to-end testing
5. Conduct security testing

## DevOps Tasks
1. Set up CI/CD pipeline
2. Create Docker configuration
3. Configure deployment environments
4. Set up monitoring and logging
        """,
        "backend_developer_code_gen": """
// Here's the implementation for the user authentication service

const express = require('express');
const router = express.Router();
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const auth = require('../middleware/auth');

// @route   POST api/users
// @desc    Register a user
// @access  Public
router.post('/', async (req, res) => {
  const { name, email, password } = req.body;

  try {
    // Check if user already exists
    let user = await User.findOne({ email });
    if (user) {
      return res.status(400).json({ msg: 'User already exists' });
    }

    // Create new user
    user = new User({
      name,
      email,
      password
    });

    // Hash password
    const salt = await bcrypt.genSalt(10);
    user.password = await bcrypt.hash(password, salt);

    // Save user to database
    await user.save();

    // Create JWT token
    const payload = {
      user: {
        id: user.id
      }
    };

    jwt.sign(
      payload,
      process.env.JWT_SECRET,
      { expiresIn: 3600 },
      (err, token) => {
        if (err) throw err;
        res.json({ token });
      }
    );
  } catch (err) {
    console.error(err.message);
    res.status(500).send('Server error');
  }
});

module.exports = router;
        """,
        "ui_ux_design_specs": """
# UI/UX Design Specifications

## Color Palette
- Primary: #4285F4 (Blue)
- Secondary: #34A853 (Green)
- Accent: #FBBC05 (Yellow)
- Error: #EA4335 (Red)
- Background: #FFFFFF (White)
- Text: #202124 (Dark Gray)

## Typography
- Headings: Roboto, 24px/20px/18px for H1/H2/H3
- Body Text: Roboto, 16px
- Button Text: Roboto Medium, 14px
- Caption: Roboto Light, 12px

## Layout
- Responsive grid system with 12 columns
- Breakpoints: 480px, 768px, 1024px, 1280px
- Container max-width: 1200px
- Spacing system: 8px increments (8px, 16px, 24px, 32px, etc.)

## Components
1. **Navigation**
   - Top navigation bar with logo, search, and user profile
   - Sidebar for main navigation items
   - Mobile: Bottom navigation bar

2. **Forms**
   - Input fields with floating labels
   - Validation messages inline
   - Submit buttons follow primary color scheme

3. **Cards**
   - Task cards with title, description, due date, and priority
   - Project cards with progress indicator and member avatars
   - Shadow: 0px 2px 4px rgba(0, 0, 0, 0.1)

4. **Buttons**
   - Primary: Filled, rounded corners (4px)
   - Secondary: Outlined, rounded corners (4px)
   - Icon buttons: 40px x 40px with centered icon

## User Flows
1. **Onboarding**
   - Welcome screen
   - Account creation
   - Initial setup wizard

2. **Task Management**
   - Create task flow
   - Edit task flow
   - Task completion flow

3. **Project Management**
   - Create project flow
   - Add members flow
   - Project overview flow
        """,
        "frontend_developer_code_gen": """
import React, { useState, useEffect } from 'react';
import { connect } from 'react-redux';
import { getTasks, addTask, updateTask, deleteTask } from '../../actions/taskActions';
import TaskItem from './TaskItem';
import TaskForm from './TaskForm';
import Spinner from '../layout/Spinner';

const Tasks = ({ task: { tasks, loading }, getTasks, addTask, updateTask, deleteTask }) => {
  const [current, setCurrent] = useState(null);
  const [filtered, setFiltered] = useState(null);
  const [filter, setFilter] = useState('');

  useEffect(() => {
    getTasks();
    // eslint-disable-next-line
  }, []);

  const onAddTask = (task) => {
    addTask(task);
  };

  const onUpdateTask = (task) => {
    updateTask(task);
    setCurrent(null);
  };

  const onDeleteTask = (id) => {
    deleteTask(id);
    setCurrent(null);
  };

  const onFilter = (e) => {
    const value = e.target.value;
    setFilter(value);
    
    if (value !== '') {
      setFiltered(
        tasks.filter(task => {
          const regex = new RegExp(`${value}`, 'gi');
          return task.title.match(regex) || task.description.match(regex);
        })
      );
    } else {
      setFiltered(null);
    }
  };

  const clearFilter = () => {
    setFilter('');
    setFiltered(null);
  };

  if (loading) return <Spinner />;

  return (
    <div className="task-container">
      <h1>Task Management</h1>
      <TaskForm 
        current={current} 
        onAddTask={onAddTask} 
        onUpdateTask={onUpdateTask} 
      />
      <div className="filter-container">
        <input 
          type="text" 
          placeholder="Filter tasks..." 
          value={filter}
          onChange={onFilter}
        />
        {filter && (
          <button className="btn-clear" onClick={clearFilter}>
            Clear
          </button>
        )}
      </div>
      <div className="task-list">
        {filtered !== null 
          ? filtered.map(task => (
              <TaskItem 
                key={task._id} 
                task={task} 
                setCurrent={setCurrent}
                onDeleteTask={onDeleteTask}
              />
            ))
          : tasks.map(task => (
              <TaskItem 
                key={task._id} 
                task={task} 
                setCurrent={setCurrent}
                onDeleteTask={onDeleteTask}
              />
            ))
        }
      </div>
    </div>
  );
};

const mapStateToProps = state => ({
  task: state.task
});

export default connect(
  mapStateToProps, 
  { getTasks, addTask, updateTask, deleteTask }
)(Tasks);
        """
    }
    
    # Get the appropriate mock response or use a default
    response_text = mock_responses.get(agent_stage_hint, "This is a mock response for testing purposes.")
    
    # If the response is a list, join it with newlines
    if isinstance(response_text, list):
        response_text = "\n".join(response_text)
    
    return {"success": True, "data": response_text}

def _call_openai(prompt_text: str, model: Optional[str] = None) -> Dict[str, Any]:
    """
    Call the OpenAI API.
    
    Args:
        prompt_text (str): The prompt to send to OpenAI
        model (Optional[str], optional): The OpenAI model to use
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        import openai
        
        # Get API key and model name from environment variables or argument
        api_key = os.environ.get("OPENAI_API_KEY")
        model_name = model or os.environ.get("OPENAI_MODEL_NAME", DEFAULT_OPENAI_MODEL)
        
        if not api_key:
            return {"success": False, "error": "OPENAI_API_KEY environment variable not set"}
        
        # Configure the OpenAI client
        client = openai.OpenAI(api_key=api_key)
        
        # Create a chat completion
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt_text}
            ]
        )
        
        # Extract the text from the response
        return {"success": True, "data": response.choices[0].message.content}
    
    except ImportError:
        return {
            "success": False, 
            "error": "OpenAI package not installed. Run: pip install openai"
        }
    except Exception as e:
        return {"success": False, "error": f"Error calling OpenAI API: {str(e)}"}