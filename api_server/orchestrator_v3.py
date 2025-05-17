"""
Orchestrator module for the Multi-Agent AI Orchestration System (Version 3).

This module contains the enhanced Orchestrator class, which manages the workflow between
different AI agents, handles task dependencies, and integrates with a single IDE
to generate a complete codebase rather than text files.
"""

import uuid
import logging
from typing import Dict, List, Any, Tuple, Optional

from api_server.agent_prompts_v3 import (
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

class OrchestratorV3:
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
        
        logger.info(f"OrchestratorV3 initialized with LLM provider: {llm_provider}")
    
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
            "ui_ux_request_fulfilled": False,
            "generated_files": []  # New field to track generated files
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
                
                # If this is a UI/UX Designer task, include it as ui_ux_specs
                if dep_task["agent"] == "UI_UX_Designer":
                    input_data["ui_ux_specs"] = dep_output
        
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
                
                # If successful, initialize the project in the IDE
                if llm_response["success"]:
                    # Extract project name from the requirements
                    requirements = llm_response["data"]
                    project_name = "Generated Project"
                    for line in requirements.split("\n"):
                        if line.startswith("Project:"):
                            project_name = line.replace("Project:", "").strip()
                            break
                    
                    # Initialize the project in the IDE
                    self.ide.initialize_project(
                        project_name=project_name,
                        project_description=input_data.get("initial_request", "")
                    )
                    
                    # Create a README.md file with the project requirements
                    self.ide.create_file(
                        file_path="README.md",
                        content=f"# {project_name}\n\n## Project Requirements\n\n{requirements}",
                        agent="Project_Manager"
                    )
                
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
            
            # If successful, create a system design document in the IDE
            if llm_response["success"]:
                self.ide.create_file(
                    file_path="design/system_architecture.md",
                    content=f"# System Architecture\n\n{llm_response['data']}",
                    agent="System_Architect"
                )
            
        elif task["agent"] == "Backend_Developer":
            # Backend Developer: Generate code using the code generator
            logger.info(f"Generating code for Backend Developer task {task['id']}")
            code_gen_result = self.code_generator.generate_code(
                agent="Backend_Developer",
                task_description=task["description"],
                context=input_data
            )
            
            if code_gen_result["success"]:
                # Store the generated files in the task
                task["generated_files"] = code_gen_result["data"]["files"]
                llm_response = {
                    "success": True,
                    "data": code_gen_result["data"]["raw_response"]
                }
            else:
                llm_response = {
                    "success": False,
                    "error": code_gen_result.get("error", "Unknown error in code generation")
                }
            
        elif task["agent"] == "UI_UX_Designer":
            # UI/UX Designer: Generate design specs using the code generator
            logger.info(f"Generating design specs for UI/UX Designer task {task['id']}")
            design_gen_result = self.code_generator.generate_code(
                agent="UI_UX_Designer",
                task_description=task["description"],
                context=input_data
            )
            
            if design_gen_result["success"]:
                # Store the generated file in the task
                task["generated_files"] = [design_gen_result["data"]["file"]]
                llm_response = {
                    "success": True,
                    "data": design_gen_result["data"]["raw_response"]
                }
            else:
                llm_response = {
                    "success": False,
                    "error": design_gen_result.get("error", "Unknown error in design generation")
                }
            
        elif task["agent"] == "Frontend_Developer":
            # Frontend Developer: Generate code using the code generator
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
            
            logger.info(f"Generating code for Frontend Developer task {task['id']}")
            code_gen_result = self.code_generator.generate_code(
                agent="Frontend_Developer",
                task_description=task["description"],
                context=input_data
            )
            
            if code_gen_result["success"]:
                # Store the generated files in the task
                task["generated_files"] = code_gen_result["data"]["files"]
                llm_response = {
                    "success": True,
                    "data": code_gen_result["data"]["raw_response"]
                }
            else:
                llm_response = {
                    "success": False,
                    "error": code_gen_result.get("error", "Unknown error in code generation")
                }
            
        else:
            # Unsupported agent
            task["status"] = TASK_STATUS_ERROR
            task["output_content"] = f"Error: Unsupported agent: {task['agent']}"
            return
        
        # Handle the LLM response
        if llm_response["success"]:
            # Store the output in shared memory
            output_content = llm_response["data"]
            memory.set_data(task["output_key_in_shared_memory"], output_content)
            
            # Update the task
            task["status"] = TASK_STATUS_COMPLETED
            task["output_content"] = output_content
            
            # If this is a System Architect task, parse dependencies
            if task["agent"] == "System_Architect":
                memory.set_data("architect_output", output_content)
                self._parse_dependencies_and_create_tasks(output_content, task["id"])
                
            logger.info(f"Task {task['id']} completed successfully")
        else:
            # Handle error
            error_message = llm_response.get("error", "Unknown error")
            task["status"] = TASK_STATUS_ERROR
            task["output_content"] = f"Error: {error_message}"
            logger.error(f"Error processing task {task['id']}: {error_message}")
    
    def _parse_dependencies_and_create_tasks(self, architect_output: str, sa_task_id: str) -> List[Dict[str, Any]]:
        """
        Parse dependencies from the System Architect's output and create tasks for them.
        
        Args:
            architect_output (str): The System Architect's design output
            sa_task_id (str): The ID of the System Architect task
            
        Returns:
            list: List of created dependency tasks
        """
        dependency_tasks = []
        
        # Find all lines starting with '@'
        for line in architect_output.split('\n'):
            line = line.strip()
            if line.startswith('@'):
                # Extract agent name and task description
                for agent in VALID_AGENTS:
                    if line.startswith(f"@{agent}"):
                        # Extract the task description and dependencies
                        parts = line.split('-', 1)
                        if len(parts) == 2:
                            task_desc_with_deps = parts[1].strip()
                            
                            # Check if there are explicit dependencies
                            depends_on = []
                            if "[NEEDS" in task_desc_with_deps and "]" in task_desc_with_deps:
                                # Extract the dependencies
                                task_desc_parts = task_desc_with_deps.split("[NEEDS", 1)
                                task_description = task_desc_parts[0].strip()
                                
                                # Extract the dependency keys
                                deps_part = task_desc_parts[1].split("]", 1)[0].strip()
                                dep_keys = [d.strip() for d in deps_part.split(",")]
                                
                                # For each dependency key, find the corresponding task
                                for dep_key in dep_keys:
                                    if dep_key == "SA_Design_Output":
                                        # This is a dependency on the SA task itself
                                        depends_on.append(sa_task_id)
                                    else:
                                        # This might be a dependency on another task
                                        # For now, we'll just note it and handle it later
                                        logger.info(f"Dependency on {dep_key} noted for later resolution")
                            else:
                                task_description = task_desc_with_deps
                            
                            # Create a task for this dependency
                            task = self._create_task(
                                agent=agent,
                                description=task_description,
                                input_data_keys=["pm_structured_requirements", "architect_output"],
                                depends_on=depends_on,
                                delegated_from_task_id=sa_task_id
                            )
                            
                            # If this is a Frontend task, it might need UI/UX input
                            if agent == "Frontend_Developer":
                                task["needs_ui_ux_input"] = True
                            
                            dependency_tasks.append(task)
                        break
        
        # Now that all tasks are created, resolve any remaining dependencies
        for task in dependency_tasks:
            # For simplicity, we'll make Frontend_Developer tasks depend on Backend_Developer tasks
            if task["agent"] == "Frontend_Developer":
                for other_task in dependency_tasks:
                    if other_task["agent"] == "Backend_Developer" and other_task["id"] not in task["depends_on"]:
                        task["depends_on"].append(other_task["id"])
                        task["status"] = TASK_STATUS_BLOCKED
                        logger.info(f"Added dependency: {task['id']} depends on {other_task['id']}")
        
        logger.info(f"Created {len(dependency_tasks)} dependency tasks")
        return dependency_tasks
    
    def _process_pending_tasks(self) -> bool:
        """
        Process all pending tasks that are ready to be processed.
        
        Returns:
            bool: True if any tasks were processed, False otherwise
        """
        # Update task statuses based on dependencies
        self._update_task_statuses()
        
        # Check for deadlocks
        if self._detect_deadlock():
            return False
        
        # Process ready tasks
        processed_any = False
        for task in self.tasks:
            if task["status"] == TASK_STATUS_READY_TO_PROCESS:
                self._process_task(task)
                processed_any = True
        
        return processed_any
    
    def initiate_project(self, initial_request_text: str) -> Dict[str, Any]:
        """
        Initiate a new project based on the user's initial request.
        
        Args:
            initial_request_text (str): The user's initial project request
            
        Returns:
            dict: A dictionary with the PM's questions or error information
        """
        logger.info("Initiating new project")
        
        # Reset tasks and deadlock status
        self.tasks = []
        self.deadlock_detected = False
        memory.set_data("deadlock_detected", False)
        
        # Store the initial request in shared memory
        memory.set_data("initial_request", initial_request_text)
        
        # Create a task for the PM Agent (Stage 1)
        pm_task = self._create_task(
            agent="Project_Manager",
            description="Generate clarifying questions",
            input_data_keys=["initial_request"]
        )
        
        # Process the task
        self._process_task(pm_task)
        
        # Check if the task was completed successfully
        if pm_task["status"] == TASK_STATUS_COMPLETED:
            logger.info("PM questions generated successfully")
            pm_questions = memory.get_data(pm_task["output_key_in_shared_memory"])
            return {
                "success": True,
                "data": {
                    "pm_questions": pm_questions
                }
            }
        else:
            error_message = pm_task.get("output_content", "Unknown error")
            logger.error(f"Error generating PM questions: {error_message}")
            return {
                "success": False,
                "error": error_message
            }
    
    def process_pm_clarifications(self, user_answers_text: str, original_initial_request: str) -> Dict[str, Any]:
        """
        Process the user's answers to the PM's clarifying questions.
        
        Args:
            user_answers_text (str): The user's answers to the PM's questions
            original_initial_request (str): The original initial request
            
        Returns:
            dict: A dictionary with the results or error information
        """
        logger.info("Processing user answers")
        
        # Store the user's answers in shared memory
        memory.set_data("user_answers", user_answers_text)
        
        # Create a task for the PM Agent (Stage 2)
        pm_task = self._create_task(
            agent="Project_Manager",
            description="Generate structured requirements",
            input_data_keys=["initial_request", "user_answers"]
        )
        
        # Process the PM task
        self._process_task(pm_task)
        
        # Check if the PM task was completed successfully
        if pm_task["status"] != TASK_STATUS_COMPLETED:
            error_message = pm_task.get("output_content", "Unknown error")
            logger.error(f"Error generating PM structured requirements: {error_message}")
            return {
                "success": False,
                "error": error_message
            }
        
        # Store the PM's structured requirements in shared memory
        pm_structured_requirements = memory.get_data(pm_task["output_key_in_shared_memory"])
        memory.set_data("pm_structured_requirements", pm_structured_requirements)
        
        # Create a task for the System Architect
        sa_task = self._create_task(
            agent="System_Architect",
            description="Generate system design and dependencies",
            input_data_keys=["pm_structured_requirements"]
        )
        
        # Process the SA task
        self._process_task(sa_task)
        
        # Check if the SA task was completed successfully
        if sa_task["status"] != TASK_STATUS_COMPLETED:
            error_message = sa_task.get("output_content", "Unknown error")
            logger.error(f"Error generating System Architect design: {error_message}")
            return {
                "success": False,
                "error": error_message
            }
        
        # Store the System Architect's output in shared memory
        architect_output = memory.get_data(sa_task["output_key_in_shared_memory"])
        memory.set_data("architect_output", architect_output)
        
        # Create a task for the PM Agent (Stage 3) to analyze the architect's output and delegate tasks
        pm_delegation_task = self._create_task(
            agent="Project_Manager",
            description="Analyze architect output and delegate tasks",
            input_data_keys=["pm_structured_requirements", "architect_output"]
        )
        
        # Process the PM delegation task
        self._process_task(pm_delegation_task)
        
        # Check if the PM delegation task was completed successfully
        if pm_delegation_task["status"] != TASK_STATUS_COMPLETED:
            error_message = pm_delegation_task.get("output_content", "Unknown error")
            logger.error(f"Error in PM task delegation: {error_message}")
            return {
                "success": False,
                "error": error_message
            }
        
        # Parse the PM's delegated tasks and create tasks for them
        pm_delegated_tasks = memory.get_data(pm_delegation_task["output_key_in_shared_memory"])
        self._parse_dependencies_and_create_tasks(pm_delegated_tasks, pm_delegation_task["id"])
        
        # Process all pending tasks (dependencies created by the PM)
        while self._process_pending_tasks():
            pass
        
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
            dict: A dictionary with the file data or error information
        """
        file_data = self.ide.get_file(file_path)
        
        if file_data:
            return {
                "success": True,
                "data": file_data
            }
        else:
            return {
                "success": False,
                "error": f"File not found: {file_path}"
            }
    
    def update_file(self, file_path: str, content: str, agent: str) -> Dict[str, Any]:
        """
        Update a file in the IDE.
        
        Args:
            file_path (str): The path to the file
            content (str): The new content of the file
            agent (str): The agent updating the file
            
        Returns:
            dict: A dictionary with the updated file metadata or error information
        """
        try:
            file_metadata = self.ide.update_file(file_path, content, agent)
            
            # Export the project to the filesystem
            self.ide.export_project()
            
            return {
                "success": True,
                "data": {
                    "file_metadata": file_metadata
                }
            }
        except Exception as e:
            logger.error(f"Error updating file: {str(e)}")
            return {
                "success": False,
                "error": f"Error updating file: {str(e)}"
            }
    
    def create_file(self, file_path: str, content: str, agent: str) -> Dict[str, Any]:
        """
        Create a file in the IDE.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            agent (str): The agent creating the file
            
        Returns:
            dict: A dictionary with the created file metadata or error information
        """
        try:
            file_metadata = self.ide.create_file(file_path, content, agent)
            
            # Export the project to the filesystem
            self.ide.export_project()
            
            return {
                "success": True,
                "data": {
                    "file_metadata": file_metadata
                }
            }
        except Exception as e:
            logger.error(f"Error creating file: {str(e)}")
            return {
                "success": False,
                "error": f"Error creating file: {str(e)}"
            }
    
    def delete_file(self, file_path: str, agent: str) -> Dict[str, Any]:
        """
        Delete a file from the IDE.
        
        Args:
            file_path (str): The path to the file
            agent (str): The agent deleting the file
            
        Returns:
            dict: A dictionary with the result of the deletion
        """
        try:
            result = self.ide.delete_file(file_path, agent)
            
            # Export the project to the filesystem
            self.ide.export_project()
            
            if result:
                return {
                    "success": True,
                    "data": {
                        "message": f"File {file_path} deleted successfully"
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"File not found: {file_path}"
                }
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return {
                "success": False,
                "error": f"Error deleting file: {str(e)}"
            }