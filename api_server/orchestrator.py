"""
Orchestrator module for the Multi-Agent AI Orchestration System.

This module contains the enhanced Orchestrator class, which manages the workflow between
different AI agents, handles task dependencies, and integrates with a single IDE
to generate a complete codebase rather than text files.

Note: This is version 3 of the orchestrator with enhanced IDE integration.
"""

import uuid
import logging
import time
from typing import Dict, List, Any, Tuple, Optional, Union
import json
import os

from api_server.agent_prompts import (
    PM_AGENT_PROMPT_STAGE_1_TEMPLATE,
    PM_AGENT_PROMPT_STAGE_2_TEMPLATE,
    PM_AGENT_PROMPT_STAGE_3_TEMPLATE,
    SYSTEM_ARCHITECT_PROMPT_TEMPLATE,
    BACKEND_DEVELOPER_PROMPT_TEMPLATE,
    UI_UX_DESIGNER_PROMPT_TEMPLATE,
    FRONTEND_DEVELOPER_PROMPT_TEMPLATE
)
from api_server.llm_service import call_llm, estimate_tokens
from api_server.shared_memory import memory
from api_server.ide_integration import IDEIntegration
from api_server.vscode_integration import VSCodeIntegration
from api_server.code_generator import CodeGenerator
from api_server.agent_permissions import check_permission, get_agent_permissions

# --- Common logger setup (shared across the app) ---
from logging.handlers import RotatingFileHandler

LOG_FILE = 'agenteam.log'
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 10

_common_logger = None

def get_common_logger():
    global _common_logger
    if (_common_logger is None):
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

# Valid agent names for dependency logging
VALID_AGENTS = [
    "UI_UX_Designer",
    "Backend_Developer",
    "Frontend_Developer"
]

# Task status constants
TASK_STATUS_PENDING = "pending"
TASK_STATUS_READY_TO_PROCESS = "ready_to_process"
TASK_STATUS_PROCESSING = "processing"
TASK_STATUS_COMPLETED = "completed"
TASK_STATUS_ERROR = "error"
TASK_STATUS_BLOCKED = "blocked"
TASK_STATUS_NEEDS_UI_UX_INPUT = "needs_ui_ux_input"

# Map agent roles to LLM providers and models (can be set via env or hardcoded)
AGENT_LLM_CONFIG = {
    "System_Architect": {"provider": "gemini", "model": "gemini-2.0-flash"},  # Changed to more stable model
    "Backend_Developer": {"provider": "ollama", "model": "llama2"},
    "Frontend_Developer": {"provider": "openai", "model": "gpt-4"},
    "UI_UX_Designer": {"provider": "gemini", "model": "gemini-2.0-flash"},  # Changed to more stable model
    "Project_Manager": {"provider": "gemini", "model": "gemini-2.0-flash"},  # Changed to more stable model
}

AGENT_LLM_CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'agent_llm_config.json')

def load_agent_llm_config():
    if os.path.exists(AGENT_LLM_CONFIG_PATH):
        try:
            with open(AGENT_LLM_CONFIG_PATH, 'r') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    AGENT_LLM_CONFIG.clear()
                    AGENT_LLM_CONFIG.update(data)
                    logger.info('Loaded AGENT_LLM_CONFIG from file.')
        except Exception as e:
            logger.error(f'Failed to load AGENT_LLM_CONFIG: {e}')

def save_agent_llm_config():
    try:
        with open(AGENT_LLM_CONFIG_PATH, 'w') as f:
            json.dump(AGENT_LLM_CONFIG, f, indent=2)
        logger.info('Saved AGENT_LLM_CONFIG to file.')
    except Exception as e:
        logger.error(f'Failed to save AGENT_LLM_CONFIG: {e}')

# Load config at module import
load_agent_llm_config()

# Save the updated config
save_agent_llm_config()

def get_llm_config_for_agent(agent_name: str):
    return AGENT_LLM_CONFIG.get(agent_name, {"provider": "gemini", "model": "gemini-2.0-flash"})

class Orchestrator:
    """
    Enhanced orchestrator that integrates with a single IDE to generate
    a complete codebase rather than text files.
    """
    
    def __init__(self, llm_provider="gemini", project_root="generated_project", use_vscode=False):
        """
        Initialize the orchestrator.
        
        Args:
            llm_provider (str): The LLM provider to use ("gemini", "ollama", or "openai")
            project_root (str): The root directory for the generated project
            use_vscode (bool): Whether to use VSCode integration
        """
        self.llm_provider = llm_provider
        self.tasks = []
        self.deadlock_detected = False
        self.use_vscode = use_vscode
        
        # Initialize IDE integration with enhanced capabilities
        if use_vscode:
            self.ide = VSCodeIntegration(project_root=project_root)
            self.vscode_url = self.ide.get_vscode_url()
            logger.info(f"Using VSCode integration with URL: {self.vscode_url}")
        else:
            self.ide = IDEIntegration(project_root=project_root, llm_provider=llm_provider)
            self.vscode_url = None
        
        # Initialize code generator
        self.code_generator = CodeGenerator(self.ide, llm_provider=llm_provider)  # Accept VSCodeIntegration or IDEIntegration
        
        logger.info(f"Orchestrator initialized with LLM provider: {llm_provider}")
    
    def _generate_task_id(self) -> str:
        """
        Generate a unique task ID.
        
        Returns:
            str: A unique task ID
        """
        return str(uuid.uuid4())[:8]
    
    def _create_task(self, agent: str, description: str, input_data_keys: Optional[List[str]] = None, 
                    depends_on: Optional[List[str]] = None, delegated_from_task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new task.
        
        Args:
            agent (str): The agent responsible for the task
            description (str): Description of the task
            input_data_keys (Optional[List[str]], optional): List of keys to fetch data from shared memory
            depends_on (Optional[List[str]], optional): List of task IDs this task depends on
            delegated_from_task_id (Optional[str], optional): ID of the task that delegated this task
            
        Returns:
            dict: The created task
        """
        task_id = self._generate_task_id()
        output_key = f"output_task_{task_id}"
        
        task = {
            "id": task_id,
            "agent": agent,
            "status": TASK_STATUS_PENDING,
            "description": description,
            "input_data_keys": input_data_keys or [],
            "depends_on": depends_on or [],
            "output_key_in_shared_memory": output_key,
            "output_content": None,
            "delegated_from_task_id": delegated_from_task_id,
            "ui_ux_request_fulfilled": False
        }
        
        # If there are dependencies, mark the task as blocked until dependencies are resolved
        if depends_on and len(depends_on) > 0:
            task["status"] = TASK_STATUS_BLOCKED
        else:
            task["status"] = TASK_STATUS_READY_TO_PROCESS
        
        self.tasks.append(task)
        logger.info(f"Created task {task_id} for {agent}: {description}")
        
        return task
    
    def _get_task_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a task by its ID.
        
        Args:
            task_id (str): The ID of the task to get
            
        Returns:
            dict or None: The task with the given ID, or None if not found
        """
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None
    
    def _update_task_statuses(self) -> bool:
        """
        Update the status of all tasks based on their dependencies.
        
        Returns:
            bool: True if any task status was updated, False otherwise
        """
        updated = False
        
        for task in self.tasks:
            # Skip tasks that are already processing, completed, or have errors
            if task["status"] in [TASK_STATUS_PROCESSING, TASK_STATUS_COMPLETED, TASK_STATUS_ERROR]:
                continue
            
            # Check if all dependencies are completed
            if task["status"] == TASK_STATUS_BLOCKED or task["status"] == TASK_STATUS_PENDING:
                all_dependencies_completed = True
                
                for dep_id in task["depends_on"]:
                    dep_task = self._get_task_by_id(dep_id)
                    if not dep_task or dep_task["status"] != TASK_STATUS_COMPLETED:
                        all_dependencies_completed = False
                        break
                
                if all_dependencies_completed:
                    task["status"] = TASK_STATUS_READY_TO_PROCESS
                    updated = True
                    logger.info(f"Task {task['id']} is now ready to process")
        
        return updated
    
    def _detect_deadlock(self) -> bool:
        """
        Detect if there's a deadlock in the task dependencies.
        
        A deadlock is detected if there are pending/blocked tasks but no tasks
        are ready to process or currently processing.
        
        Returns:
            bool: True if a deadlock is detected, False otherwise
        """
        has_pending_or_blocked = False
        has_ready_or_processing = False
        
        for task in self.tasks:
            if task["status"] in [TASK_STATUS_PENDING, TASK_STATUS_BLOCKED]:
                has_pending_or_blocked = True
            
            if task["status"] in [TASK_STATUS_READY_TO_PROCESS, TASK_STATUS_PROCESSING]:
                has_ready_or_processing = True
        
        # If there are pending/blocked tasks but no ready/processing tasks, it's a deadlock
        deadlock = has_pending_or_blocked and not has_ready_or_processing
        
        if deadlock:
            logger.warning("Deadlock detected: There are pending/blocked tasks but no tasks are ready to process")
            self.deadlock_detected = True
            
            # Store deadlock information in shared memory
            memory.set_data("deadlock_detected", True)
            memory.set_data("deadlock_info", {
                "message": "Deadlock detected: There are pending/blocked tasks but no tasks are ready to process",
                "pending_tasks": [t for t in self.tasks if t["status"] in [TASK_STATUS_PENDING, TASK_STATUS_BLOCKED]]
            })
        
        return deadlock
    
    def _process_task(self, task: Dict[str, Any]) -> None:
        """
        Process a single task by calling the appropriate agent.
        
        Args:
            task (dict): The task to process
        """
        # Mark the task as processing
        task["status"] = TASK_STATUS_PROCESSING
        
        # Special handling for System Architect to avoid permission issues
        if task["agent"] == "System_Architect":
            logger.info("Processing System Architect task with special handling")
            # Ensure System Architect doesn't try to use any special panels or features
            task["permissions"] = {
                "use_vscode": False,
                "use_mcp": False,
                "use_system_architect_panel": False,
                "use_code_panel": False
            }
        
        # Prepare input data from shared memory
        input_data = {}
        for key in task["input_data_keys"]:
            data = memory.get_data(key)
            if data is not None:
                input_data[key] = data
        
        # For tasks with dependencies, also include outputs from dependent tasks
        for dep_id in task["depends_on"]:
            dep_task = self._get_task_by_id(dep_id)
            if dep_task and dep_task["status"] == TASK_STATUS_COMPLETED:
                dep_output_key = dep_task["output_key_in_shared_memory"]
                dep_output = memory.get_data(dep_output_key)
                if dep_output is not None:
                    input_data[f"output_from_{dep_id}"] = dep_output
        
        # Apply agent permissions
        agent_name = task["agent"]
        try:
            # Store agent permissions in the task for reference
            task["permissions"] = get_agent_permissions(agent_name)
            # Log permissions for debugging
            logger.info(f"Agent {agent_name} permissions: {task['permissions']}")
        except Exception as e:
            # Handle permission errors gracefully
            logger.error(f"Error applying permissions for {agent_name}: {str(e)}")
            # Set default permissions to avoid issues
            task["permissions"] = {
                "use_vscode": False,
                "use_mcp": False,
                "use_system_architect_panel": False,
                "use_code_panel": False
            }
        
        # Get LLM config for the agent
        llm_config = get_llm_config_for_agent(agent_name)
        llm_provider = llm_config["provider"]
        llm_model = llm_config["model"]
        
        # Process the task based on the agent and description
        if task["agent"] == "Project_Manager":
            if task["description"] == "Generate clarifying questions":
                # PM Stage 1: Generate questions
                populated_prompt = PM_AGENT_PROMPT_STAGE_1_TEMPLATE.format(
                    initial_user_request=input_data.get("initial_request", "")
                )
                
                logger.info(f"Generating PM questions for task {task['id']}")
                llm_response = call_llm(llm_provider, populated_prompt, "pm_stage_1", model=llm_model)
                
            elif task["description"] == "Generate structured requirements":
                # PM Stage 2: Generate structured requirements
                populated_prompt = PM_AGENT_PROMPT_STAGE_2_TEMPLATE.format(
                    initial_user_request=input_data.get("initial_request", ""),
                    user_answers=input_data.get("user_answers", "")
                )
                
                logger.info(f"Generating PM structured requirements for task {task['id']}")
                llm_response = call_llm(llm_provider, populated_prompt, "pm_stage_2", model=llm_model)
                
            elif task["description"] == "Analyze architect output and delegate tasks":
                # PM Stage 3: Analyze architect output and delegate tasks
                populated_prompt = PM_AGENT_PROMPT_STAGE_3_TEMPLATE.format(
                    structured_requirements=input_data.get("pm_structured_requirements", ""),
                    architect_output=input_data.get("architect_output", "")
                )
                
                logger.info(f"PM analyzing architect output and delegating tasks for task {task['id']}")
                llm_response = call_llm(llm_provider, populated_prompt, "pm_stage_3", model=llm_model)
                
            else:
                # Unsupported PM task
                task["status"] = TASK_STATUS_ERROR
                task["output_content"] = f"Error: Unsupported PM task: {task['description']}"
                return
                
        elif task["agent"] == "System_Architect":
            # System Architect: Generate design and dependencies
            requirements = input_data.get("pm_structured_requirements", "")
            
            # Log the requirements for debugging
            logger.debug(f"System Architect input requirements: {requirements[:100]}...")
            
            # Ensure System Architect doesn't try to use any special panels or features
            # that might not be implemented
            task["permissions"] = {
                "use_vscode": False,
                "use_mcp": False,
                "use_system_architect_panel": False,
                "use_code_panel": False
            }
            logger.info(f"Reset System Architect permissions to avoid panel issues: {task['permissions']}")
            
            # Use the simplified prompt template
            populated_prompt = SYSTEM_ARCHITECT_PROMPT_TEMPLATE.format(
                structured_requirements_from_pm=requirements
            )
            
            # Log detailed information about the prompt
            prompt_length = len(populated_prompt)
            token_estimate, _ = estimate_tokens(populated_prompt, llm_provider)
            logger.info(f"System Architect prompt: {prompt_length} chars, ~{token_estimate} tokens")
            logger.info(f"Generating System Architect design for task {task['id']}")
            
            # Try with the configured model first
            llm_response = call_llm(llm_provider, populated_prompt, "system_architect", model=llm_model)
            
            # If the primary model fails, try fallback options
            if not llm_response.get("success", False):
                logger.warning(f"Primary model {llm_model} failed for System Architect. Trying fallback options.")
                
                # Try with a different Gemini model if the current one is Gemini
                if llm_provider.lower() == "gemini":
                    fallback_model = "gemini-2.0-flash"
                    logger.info(f"Trying fallback Gemini model: {fallback_model}")
                    llm_response = call_llm(llm_provider, populated_prompt, "system_architect", model=fallback_model)
                
                # If still failing, try Ollama as a last resort
                if not llm_response.get("success", False) and "ollama" in AGENT_LLM_CONFIG:
                    logger.info("Trying Ollama as fallback provider")
                    ollama_config = AGENT_LLM_CONFIG.get("Backend_Developer", {})
                    llm_response = call_llm("ollama", populated_prompt, "system_architect", model=ollama_config.get("model", "llama2"))
            
        elif task["agent"] == "Backend_Developer":
            # Backend Developer: Generate code
            populated_prompt = BACKEND_DEVELOPER_PROMPT_TEMPLATE.format(
                project_requirements_summary=input_data.get("pm_structured_requirements", ""),
                system_architect_specs=input_data.get("architect_output", ""),
                backend_task_description=task["description"]
            )
            
            logger.info(f"Generating code for Backend Developer task {task['id']}")
            
            # Check if Backend Developer has permission to use VSCode
            if check_permission("Backend_Developer", "use_vscode") and self.use_vscode:
                # Use VSCode integration for code generation
                logger.info(f"Backend Developer using VSCode integration for task {task['id']}")
                # Generate code using VSCode integration
                llm_response = call_llm(llm_provider, populated_prompt, "backend_developer_code_gen", model=llm_model)
                # Store the VSCode URL in the task output for frontend reference
                task["vscode_url"] = self.vscode_url
            else:
                # Use regular code generation
                llm_response = call_llm(llm_provider, populated_prompt, "backend_developer_code_gen", model=llm_model)
            
        elif task["agent"] == "UI_UX_Designer":
            # UI/UX Designer: Generate design specs
            populated_prompt = UI_UX_DESIGNER_PROMPT_TEMPLATE.format(
                project_requirements_summary=input_data.get("pm_structured_requirements", ""),
                system_architect_overview=input_data.get("architect_output", ""),
                design_task_description=task["description"]
            )
            
            logger.info(f"Generating design specs for UI/UX Designer task {task['id']}")
            llm_response = call_llm(llm_provider, populated_prompt, "ui_ux_design_specs", model=llm_model)
            
        elif task["agent"] == "Frontend_Developer":
            # Frontend Developer: Generate code
            # Check if this task needs UI/UX input
            if task.get("needs_ui_ux_input", False) and not task.get("ui_ux_request_fulfilled", False):
                # Create a UI/UX Designer task if not already created
                if not any(t["agent"] == "UI_UX_Designer" and t["delegated_from_task_id"] == task["id"] for t in self.tasks):
                    ui_ux_task = self._create_task(
                        agent="UI_UX_Designer",
                        description=f"Design UI/UX for: {task['description']}",
                        input_data_keys=["pm_structured_requirements", "architect_output"],
                        delegated_from_task_id=task["id"]
                    )
                    
                    # Add the UI/UX task as a dependency for this frontend task
                    task["depends_on"].append(ui_ux_task["id"])
                
                # Mark the frontend task as blocked until UI/UX input is received
                task["status"] = TASK_STATUS_NEEDS_UI_UX_INPUT
                return
            
            # Get UI/UX design specs if available
            ui_ux_specs = ""
            for dep_id in task["depends_on"]:
                dep_task = self._get_task_by_id(dep_id)
                if dep_task and dep_task["agent"] == "UI_UX_Designer" and dep_task["status"] == TASK_STATUS_COMPLETED:
                    ui_ux_specs = memory.get_data(dep_task["output_key_in_shared_memory"]) or ""
                    task["ui_ux_request_fulfilled"] = True
                    break
            
            populated_prompt = FRONTEND_DEVELOPER_PROMPT_TEMPLATE.format(
                project_requirements_summary=input_data.get("pm_structured_requirements", ""),
                system_architect_specs=input_data.get("architect_output", ""),
                ui_ux_design_specs=ui_ux_specs,
                frontend_task_description=task["description"]
            )
            
            logger.info(f"Generating code for Frontend Developer task {task['id']}")
            
            # Check if Frontend Developer has permission to use VSCode
            if check_permission("Frontend_Developer", "use_vscode") and self.use_vscode:
                # Use VSCode integration for code generation
                logger.info(f"Frontend Developer using VSCode integration for task {task['id']}")
                # Generate code using VSCode integration
                llm_response = call_llm(llm_provider, populated_prompt, "frontend_developer_code_gen", model=llm_model)
                # Store the VSCode URL in the task output for frontend reference
                task["vscode_url"] = self.vscode_url
            else:
                # Use regular code generation
                llm_response = call_llm(llm_provider, populated_prompt, "frontend_developer_code_gen", model=llm_model)
            
        else:
            # Unsupported agent
            task["status"] = TASK_STATUS_ERROR
            task["output_content"] = f"Error: Unsupported agent: {task['agent']}"
            return
        
        # Check if the LLM call was successful
        if not llm_response.get("success", False):
            error_message = llm_response.get('error', 'Unknown error')
            
            # Enhanced error logging with more context
            logger.error(f"Error calling LLM for task {task['id']}: {error_message}")
            logger.error(f"Task details: agent={task['agent']}, provider={llm_provider}, model={llm_model}")
            
            # For System Architect errors, log additional diagnostic information
            if task["agent"] == "System_Architect":
                logger.error(f"System Architect task failed. Context length: {len(populated_prompt)} characters")
                logger.error(f"This might be a temporary API issue or a problem with the specific model: {llm_model}")
                
                # Store error details in shared memory for frontend display
                memory.set_data("system_architect_error", {
                    "message": error_message,
                    "provider": llm_provider,
                    "model": llm_model,
                    "timestamp": time.time(),
                    "task_id": task["id"],
                    "context_length": len(populated_prompt)
                })
            
            task["status"] = TASK_STATUS_ERROR
            task["error_details"] = {
                "message": error_message,
                "provider": llm_provider,
                "model": llm_model,
                "timestamp": time.time()
            }
            task["output_content"] = f"Error calling LLM: {error_message}"
            return
        
        # Store the output in the task and in shared memory
        task["output_content"] = llm_response.get("data", "")
        memory.set_data(task["output_key_in_shared_memory"], task["output_content"])
        
        # Log the output for debugging
        output_preview = task["output_content"][:100] + "..." if len(task["output_content"]) > 100 else task["output_content"]
        logger.info(f"Task {task['id']} output: {output_preview}")
        
        # Log the full architect output for debugging
        if task["agent"] == "System_Architect":
            logger.debug(f"System Architect output for task {task['id']} (dependencies, components, etc):\n{task['output_content']}")
        # Log the full PM delegation output for debugging
        if task["agent"] == "Project_Manager" and 'delegate' in task["description"].lower():
            logger.debug(f"PM delegation output for task {task['id']} (delegated tasks, dependencies, etc):\n{task['output_content']}")
        # Log the full backend/frontend code output for debugging
        if task["agent"] in ["Backend_Developer", "Frontend_Developer"]:
            logger.debug(f"Engineer output for {task['agent']} task {task['id']} (MCP code blocks, files, etc):\n{task['output_content']}")
        
        # Process code generation for developer tasks
        if task["agent"] in ["Backend_Developer", "Frontend_Developer"]:
            self.code_generator.process_code_generation(task)
        
        # Mark the task as completed
        task["status"] = TASK_STATUS_COMPLETED
        logger.info(f"Task {task['id']} completed")
        # Update shared memory with the latest tasks for frontend
        memory.set_data("tasks", self.tasks)
    
    def _process_tasks(self) -> None:
        """
        Process all ready tasks and update task statuses.
        """
        # Process all ready tasks
        while True:
            # Update task statuses based on dependencies
            updated = self._update_task_statuses()
            
            # Check for deadlocks
            if self._detect_deadlock():
                break
            
            # Find the next ready task
            next_task = None
            for task in self.tasks:
                if task["status"] == TASK_STATUS_READY_TO_PROCESS:
                    next_task = task
                    break
            
            # If no ready task, we're done
            if not next_task:
                break
            
            # Process the task
            self._process_task(next_task)
    
    def init_project(self, initial_request: str) -> Dict[str, Any]:
        """
        Initialize a new project with the given initial request.
        
        Args:
            initial_request (str): The initial user request
            
        Returns:
            dict: A dictionary with the generated questions
        """
        # Clear any existing data
        memory.clear_data()
        self.tasks = []
        self.deadlock_detected = False
        
        # Store the initial request
        memory.set_data("initial_request", initial_request)
        
        # Extract a project name from the initial request
        # Try to find a project name in the request using various patterns
        import re
        
        # Pattern 1: Look for "project/app/application/system/website called/named X"
        pattern1 = re.search(r'(?:project|app|application|system|website)\s+(?:called|named|for)?\s*["\']?([^"\'.,;:!?]+)["\']?', initial_request, re.IGNORECASE)
        
        # Pattern 2: Look for "create/build/develop a X"
        pattern2 = re.search(r'(?:create|build|develop|make)\s+(?:a|an)\s+([^.,;:!?]+?)(?:\s+that|\s+which|\s+to|\s+for|\.)', initial_request, re.IGNORECASE)
        
        # Pattern 3: Look for "X application/system/website"
        pattern3 = re.search(r'([A-Z][^\s.,;:!?]+(?:\s+[A-Z][^\s.,;:!?]+){0,3})\s+(?:application|system|website|app)', initial_request)
        
        if pattern1:
            project_name = pattern1.group(1).strip()
            logger.info(f"Extracted project name using pattern 1: {project_name}")
        elif pattern2:
            project_name = pattern2.group(1).strip()
            logger.info(f"Extracted project name using pattern 2: {project_name}")
        elif pattern3:
            project_name = pattern3.group(1).strip()
            logger.info(f"Extracted project name using pattern 3: {project_name}")
        else:
            # Use a simple heuristic: take the first sentence or up to 50 chars
            project_name = initial_request.split('.')[0].strip()
            if len(project_name) > 50:
                project_name = project_name[:47] + "..."
            logger.info(f"Extracted project name using fallback: {project_name}")
            
        # Limit the length and clean up
        if len(project_name) > 50:
            project_name = project_name[:47] + "..."
        
        # Remove common words that shouldn't be in the project name
        common_words = ["a", "an", "the", "this", "that", "these", "those", "create", "build", "develop", "make"]
        words = project_name.split()
        project_name = " ".join([word for word in words if word.lower() not in common_words])
        
        # Make sure we have a valid project name
        if not project_name or len(project_name) < 3:
            project_name = "Generated Project"
            
        logger.info(f"Final project name: {project_name}")
        
        # Initialize the project in the IDE with the extracted name
        project_description = initial_request or ""
        self.ide.initialize_project(project_name, project_description)
        
        # Update the code generator with the new project root
        self.code_generator.update_project_root()
        
        # Store project name and description in shared memory
        memory.set_data("project_name", project_name)
        memory.set_data("project_description", project_description)
        
        # Create the first PM task to generate clarifying questions
        pm_task = self._create_task(
            agent="Project_Manager",
            description="Generate clarifying questions",
            input_data_keys=["initial_request"]
        )
        
        # Process the task
        self._process_task(pm_task)
        
        # Check if the task was completed successfully
        if pm_task["status"] != TASK_STATUS_COMPLETED:
            logger.error(f"PM task failed: {pm_task.get('output_content', 'Unknown error')}")
            return {
                "error": pm_task.get("output_content", "Unknown error")
            }
        
        # Parse the questions from the PM output
        questions = pm_task["output_content"]
        memory.set_data("pm_questions", questions)
        
        return {
            "questions": questions,
            "project_name": project_name
        }
    
    def process_pm_clarifications(self, user_answers: str) -> Dict[str, Any]:
        """
        Process the user's answers to the PM's clarifying questions.
        
        Args:
            user_answers (str): The user's answers to the PM's questions
            
        Returns:
            dict: A dictionary with the processing results
        """
        # Store the user answers
        memory.set_data("user_answers", user_answers)
        
        # Check if there's a project name in the user answers
        # Look for lines like "Project name: XYZ" or "Name: XYZ"
        import re
        project_name_match = re.search(r'(?:project\s+name|name):\s*([^\n]+)', user_answers, re.IGNORECASE)
        
        if project_name_match:
            # Update the project name with the user-provided one
            project_name = project_name_match.group(1).strip()
            memory.set_data("project_name", project_name)
            
            # Update the project in the IDE with the refined name
            project_description = memory.get_data("project_description")
            self.ide.initialize_project(project_name, project_description)
            
            # Update the code generator with the new project root
            self.code_generator.update_project_root()
            
            logger.info(f"Updated project name to: {project_name}")
        
        # Create the PM task to generate structured requirements
        pm_task = self._create_task(
            agent="Project_Manager",
            description="Generate structured requirements",
            input_data_keys=["initial_request", "user_answers"]
        )
        
        # Process the task
        self._process_task(pm_task)
        
        # Check if the task was completed successfully
        if pm_task["status"] != TASK_STATUS_COMPLETED:
            logger.error(f"PM task failed: {pm_task.get('output_content', 'Unknown error')}")
            return {
                "error": pm_task.get("output_content", "Unknown error")
            }
        
        # Store the structured requirements
        structured_requirements = pm_task["output_content"]
        memory.set_data("pm_structured_requirements", structured_requirements)
        
        # Create the System Architect task
        architect_task = self._create_task(
            agent="System_Architect",
            description="Generate system design and dependencies",
            input_data_keys=["pm_structured_requirements"]
        )
        
        # Process the task
        self._process_task(architect_task)
        
        # Check if the task was completed successfully
        if architect_task["status"] != TASK_STATUS_COMPLETED:
            logger.error(f"Architect task failed: {architect_task.get('output_content', 'Unknown error')}")
            return {
                "error": architect_task.get("output_content", "Unknown error")
            }
        
        # Store the architect output
        architect_output = architect_task["output_content"]
        memory.set_data("architect_output", architect_output)
        
        # Create the PM task to analyze architect output and delegate tasks
        pm_delegate_task = self._create_task(
            agent="Project_Manager",
            description="Analyze architect output and delegate tasks",
            input_data_keys=["pm_structured_requirements", "architect_output"]
        )
        
        # Process the task
        self._process_task(pm_delegate_task)
        
        # Check if the task was completed successfully
        if pm_delegate_task["status"] != TASK_STATUS_COMPLETED:
            logger.error(f"PM delegate task failed: {pm_delegate_task.get('output_content', 'Unknown error')}")
            return {
                "error": pm_delegate_task.get("output_content", "Unknown error")
            }
        
        # Process all tasks
        self._process_tasks()
        
        # Store all tasks in shared memory
        memory.set_data("tasks", self.tasks)
        
        # Get the project structure from the IDE
        project_structure = self.ide.get_project_structure()
        memory.set_data("project_structure", project_structure)
        
        # Analyze the code
        code_analysis = self.ide.analyze_code()
        memory.set_data("code_analysis", code_analysis)
        
        # Analyze dependencies
        dependencies = self.ide.analyze_dependencies()
        memory.set_data("dependencies", dependencies)
        
        # Generate package files
        package_files = self.ide.generate_package_files()
        memory.set_data("package_files", package_files)
        
        # Generate tests
        test_files = self.ide.generate_tests()
        memory.set_data("test_files", test_files)
        
        # Export the project to the filesystem
        export_path = self.ide.export_project()
        memory.set_data("export_path", export_path)
        
        # Get project name
        project_name = memory.get_data("project_name")
        
        # Check for deadlocks
        if self.deadlock_detected:
            logger.warning("Returning results with deadlock warning")
            return {
                "success": True,
                "data": {
                    "project_name": project_name,
                    "tasks": self.tasks,
                    "architect_output": architect_output,
                    "project_structure": project_structure,
                    "code_analysis": code_analysis,
                    "dependencies": dependencies,
                    "package_files": package_files,
                    "test_files": test_files,
                    "export_path": export_path,
                    "deadlock_detected": True,
                    "deadlock_info": memory.get_data("deadlock_info")
                }
            }
        
        logger.info("All tasks processed successfully")
        return {
            "success": True,
            "data": {
                "project_name": project_name,
                "tasks": self.tasks,
                "architect_output": architect_output,
                "project_structure": project_structure,
                "code_analysis": code_analysis,
                "dependencies": dependencies,
                "package_files": package_files,
                "test_files": test_files,
                "export_path": export_path
            }
        }
    
    def get_project_state(self) -> Dict[str, Any]:
        """
        Get the current state of the project.
        
        Returns:
            dict: A dictionary with the current project state
        """
        # Get the project structure from the IDE
        project_structure = self.ide.get_project_structure()
        
        # Get code analysis if available, or perform it
        code_analysis = memory.get_data("code_analysis")
        if not code_analysis:
            code_analysis = self.ide.analyze_code()
        
        # Get dependencies if available, or analyze them
        dependencies = memory.get_data("dependencies")
        if not dependencies:
            dependencies = self.ide.analyze_dependencies()
        
        state = {
            "project_name": memory.get_data("project_name"),
            "initial_request": memory.get_data("initial_request"),
            "pm_questions": memory.get_data("pm_questions"),
            "user_answers": memory.get_data("user_answers"),
            "pm_structured_requirements": memory.get_data("pm_structured_requirements"),
            "architect_output": memory.get_data("architect_output"),
            "tasks": self.tasks,
            "project_structure": project_structure,
            "code_analysis": code_analysis,
            "dependencies": dependencies,
            "package_files": memory.get_data("package_files"),
            "test_files": memory.get_data("test_files"),
            "deadlock_detected": self.deadlock_detected
        }
        
        # Add VSCode URL if using VSCode integration
        if self.use_vscode:
            state["vscode_url"] = self.vscode_url
        
        if self.deadlock_detected:
            state["deadlock_info"] = memory.get_data("deadlock_info")
        
        return state
    
    def get_file(self, file_path: str) -> Dict[str, Any]:
        """
        Get a file from the IDE.
        
        Args:
            file_path (str): The path to the file
            
        Returns:
            dict: A dictionary with the file content and metadata
        """
        result = self.ide.get_file(file_path)
        return result or {}
    
    def create_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """
        Create a file in the IDE.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            
        Returns:
            dict: A dictionary with the file content and metadata
        """
        return self.ide.create_file(file_path, content, "user")
    
    def update_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """
        Update a file in the IDE.
        
        Args:
            file_path (str): The path to the file
            content (str): The new content of the file
            
        Returns:
            dict: A dictionary with the file content and metadata
        """
        return self.ide.update_file(file_path, content, "user")
    
    def delete_file(self, file_path: str) -> None:
        """
        Delete a file from the IDE.
        
        Args:
            file_path (str): The path to the file
        """
        # IDEIntegration requires agent, VSCodeIntegration does not
        from api_server.ide_integration import IDEIntegration
        if isinstance(self.ide, IDEIntegration):
            self.ide.delete_file(file_path, agent="user")
        else:
            self.ide.delete_file(file_path)