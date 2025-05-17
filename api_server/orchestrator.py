"""
Orchestrator module for the Multi-Agent AI Orchestration System.

This module contains the enhanced Orchestrator class, which manages the workflow between
different AI agents, handles task dependencies, and integrates with a single IDE
to generate a complete codebase rather than text files.

Note: This is version 3 of the orchestrator with enhanced IDE integration.
"""

import uuid
import logging
from typing import Dict, List, Any, Tuple, Optional

from api_server.agent_prompts import (
    PM_AGENT_PROMPT_STAGE_1_TEMPLATE,
    PM_AGENT_PROMPT_STAGE_2_TEMPLATE,
    PM_AGENT_PROMPT_STAGE_3_TEMPLATE,
    SYSTEM_ARCHITECT_PROMPT_TEMPLATE,
    BACKEND_DEVELOPER_PROMPT_TEMPLATE,
    UI_UX_DESIGNER_PROMPT_TEMPLATE,
    FRONTEND_DEVELOPER_PROMPT_TEMPLATE
)
from api_server.llm_service import call_llm
from api_server.shared_memory import memory
from api_server.ide_integration import IDEIntegration
from api_server.code_generator import CodeGenerator

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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

class Orchestrator:
    """
    Enhanced orchestrator that integrates with a single IDE to generate
    a complete codebase rather than text files.
    """
    
    def __init__(self, llm_provider="gemini", project_root="generated_project"):
        """
        Initialize the orchestrator.
        
        Args:
            llm_provider (str): The LLM provider to use ("gemini", "ollama", or "openai")
            project_root (str): The root directory for the generated project
        """
        self.llm_provider = llm_provider
        self.tasks = []
        self.deadlock_detected = False
        
        # Initialize IDE integration with enhanced capabilities
        self.ide = IDEIntegration(project_root=project_root, llm_provider=llm_provider)
        
        # Initialize code generator
        self.code_generator = CodeGenerator(self.ide, llm_provider=llm_provider)
        
        logger.info(f"Orchestrator initialized with LLM provider: {llm_provider}")
    
    def _generate_task_id(self) -> str:
        """
        Generate a unique task ID.
        
        Returns:
            str: A unique task ID
        """
        return str(uuid.uuid4())[:8]
    
    def _create_task(self, agent: str, description: str, input_data_keys: List[str] = None, 
                    depends_on: List[str] = None, delegated_from_task_id: str = None) -> Dict[str, Any]:
        """
        Create a new task.
        
        Args:
            agent (str): The agent responsible for the task
            description (str): Description of the task
            input_data_keys (list, optional): List of keys to fetch data from shared memory
            depends_on (list, optional): List of task IDs this task depends on
            delegated_from_task_id (str, optional): ID of the task that delegated this task
            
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
        
        # Process the task based on the agent and description
        if task["agent"] == "Project_Manager":
            if task["description"] == "Generate clarifying questions":
                # PM Stage 1: Generate questions
                populated_prompt = PM_AGENT_PROMPT_STAGE_1_TEMPLATE.format(
                    initial_user_request=input_data.get("initial_request", "")
                )
                
                logger.info(f"Generating PM questions for task {task['id']}")
                llm_response = call_llm(self.llm_provider, populated_prompt, "pm_stage_1")
                
            elif task["description"] == "Generate structured requirements":
                # PM Stage 2: Generate structured requirements
                populated_prompt = PM_AGENT_PROMPT_STAGE_2_TEMPLATE.format(
                    initial_user_request=input_data.get("initial_request", ""),
                    user_answers=input_data.get("user_answers", "")
                )
                
                logger.info(f"Generating PM structured requirements for task {task['id']}")
                llm_response = call_llm(self.llm_provider, populated_prompt, "pm_stage_2")
                
            elif task["description"] == "Analyze architect output and delegate tasks":
                # PM Stage 3: Analyze architect output and delegate tasks
                populated_prompt = PM_AGENT_PROMPT_STAGE_3_TEMPLATE.format(
                    structured_requirements=input_data.get("pm_structured_requirements", ""),
                    architect_output=input_data.get("architect_output", "")
                )
                
                logger.info(f"PM analyzing architect output and delegating tasks for task {task['id']}")
                llm_response = call_llm(self.llm_provider, populated_prompt, "pm_stage_3")
                
            else:
                # Unsupported PM task
                task["status"] = TASK_STATUS_ERROR
                task["output_content"] = f"Error: Unsupported PM task: {task['description']}"
                return
                
        elif task["agent"] == "System_Architect":
            # System Architect: Generate design and dependencies
            populated_prompt = SYSTEM_ARCHITECT_PROMPT_TEMPLATE.format(
                structured_requirements_from_pm=input_data.get("pm_structured_requirements", "")
            )
            
            logger.info(f"Generating System Architect design for task {task['id']}")
            llm_response = call_llm(self.llm_provider, populated_prompt, "system_architect")
            
        elif task["agent"] == "Backend_Developer":
            # Backend Developer: Generate code
            populated_prompt = BACKEND_DEVELOPER_PROMPT_TEMPLATE.format(
                project_requirements_summary=input_data.get("pm_structured_requirements", ""),
                system_architect_specs=input_data.get("architect_output", ""),
                backend_task_description=task["description"]
            )
            
            logger.info(f"Generating code for Backend Developer task {task['id']}")
            llm_response = call_llm(self.llm_provider, populated_prompt, "backend_developer_code_gen")
            
        elif task["agent"] == "UI_UX_Designer":
            # UI/UX Designer: Generate design specs
            populated_prompt = UI_UX_DESIGNER_PROMPT_TEMPLATE.format(
                project_requirements_summary=input_data.get("pm_structured_requirements", ""),
                system_architect_overview=input_data.get("architect_output", ""),
                design_task_description=task["description"]
            )
            
            logger.info(f"Generating design specs for UI/UX Designer task {task['id']}")
            llm_response = call_llm(self.llm_provider, populated_prompt, "ui_ux_design_specs")
            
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
            llm_response = call_llm(self.llm_provider, populated_prompt, "frontend_developer_code_gen")
            
        else:
            # Unsupported agent
            task["status"] = TASK_STATUS_ERROR
            task["output_content"] = f"Error: Unsupported agent: {task['agent']}"
            return
        
        # Check if the LLM call was successful
        if not llm_response.get("success", False):
            task["status"] = TASK_STATUS_ERROR
            task["output_content"] = f"Error calling LLM: {llm_response.get('error', 'Unknown error')}"
            return
        
        # Store the output in the task and in shared memory
        task["output_content"] = llm_response.get("data", "")
        memory.set_data(task["output_key_in_shared_memory"], task["output_content"])
        
        # Process code generation for developer tasks
        if task["agent"] in ["Backend_Developer", "Frontend_Developer"]:
            self.code_generator.process_code_generation(task)
        
        # Mark the task as completed
        task["status"] = TASK_STATUS_COMPLETED
        logger.info(f"Task {task['id']} completed")
    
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
            "questions": questions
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
        
        # Check for deadlocks
        if self.deadlock_detected:
            logger.warning("Returning results with deadlock warning")
            return {
                "success": True,
                "data": {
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
        return self.ide.get_file(file_path)
    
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
        self.ide.delete_file(file_path)