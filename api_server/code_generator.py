"""
Code Generator module for the Multi-Agent AI Orchestration System.

This module provides functionality to generate code for a codebase using
advanced code generation techniques similar to those used by GitHub Copilot.
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple, Union

from api_server.ide_integration import IDEIntegration
from api_server.vscode_integration import VSCodeIntegration
from api_server.llm_service import call_llm

# --- Common logger setup (shared across the app) ---
from logging.handlers import RotatingFileHandler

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

from api_server.ide_integration import IDEIntegration
from api_server.llm_service import call_llm

class CodeGenerator:
    """
    Generates code for a codebase using advanced code generation techniques.
    """
    
    def __init__(self, ide_integration: Union[IDEIntegration, VSCodeIntegration], llm_provider: str = "gemini"):
        """
        Initialize the code generator.
        
        Args:
            ide_integration (IDEIntegration or VSCodeIntegration): The IDE integration instance
            llm_provider (str): The LLM provider to use
        """
        self.ide = ide_integration
        self.llm_provider = llm_provider
        # Get the project root from the IDE integration
        self.project_root = ide_integration.project_root
        logger.info(f"Code Generator initialized with LLM provider: {llm_provider} and project root: {self.project_root}")
    
    def update_project_root(self):
        """
        Update the project root from the IDE integration.
        This should be called when the project root changes.
        """
        self.project_root = self.ide.project_root
        logger.info(f"Code Generator updated project root to: {self.project_root}")
    
    def process_code_generation(self, task: Dict[str, Any]) -> None:
        """
        Process code generation for a task.
        
        This method extracts code blocks from the task output and creates files in the IDE.
        
        Args:
            task (dict): The task containing the code to process
        """
        logger.info(f"Processing code generation for task {task['id']}")
        
        # Skip if the task has no output content
        if not task.get("output_content"):
            logger.warning(f"Task {task['id']} has no output content to process")
            return
        
        logger.info(f"Task output content: {task.get('output_content')}")
        files = self._parse_code_files(task["output_content"])
        
        if not files:
            logger.warning(f"No code files found in output of task {task['id']}. Output content: {task.get('output_content')}")
            return
        
        # Create or update files in the IDE
        created_files = []
        for file_path, content in files.items():
            try:
                # Check if file already exists
                existing_file = self.ide.get_file(file_path)
                if existing_file:
                    # Update existing file
                    file_metadata = self.ide.update_file(file_path, content, task["agent"])
                    logger.info(f"Updated file {file_path} for task {task['id']}")
                else:
                    # Create new file
                    file_metadata = self.ide.create_file(file_path, content, task["agent"])
                    logger.info(f"Created file {file_path} for task {task['id']}")
                
                created_files.append({
                    "path": file_path,
                    "metadata": file_metadata
                })
            except Exception as e:
                logger.error(f"Error creating/updating file {file_path}: {str(e)}")
        
        # Store the created files in the task
        task["created_files"] = created_files
        logger.info(f"Created/updated {len(created_files)} files for task {task['id']}")
    
    def generate_code(self, agent: str, task_description: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate code for a task.
        
        Args:
            agent (str): The agent generating the code
            task_description (str): Description of the task
            context (dict): Context information for code generation
            
        Returns:
            dict: Result of code generation
        """
        # Determine the type of code to generate based on the agent
        if agent == "Backend_Developer":
            return self._generate_backend_code(task_description, context)
        elif agent == "Frontend_Developer":
            return self._generate_frontend_code(task_description, context)
        elif agent == "UI_UX_Designer":
            return self._generate_ui_ux_specs(task_description, context)
        else:
            return {
                "success": False,
                "error": f"Unsupported agent for code generation: {agent}"
            }
    
    def _generate_backend_code(self, task_description: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate backend code.
        
        Args:
            task_description (str): Description of the task
            context (dict): Context information for code generation
            
        Returns:
            dict: Result of code generation
        """
        # Get project requirements and architect specs from context
        project_requirements = context.get("pm_structured_requirements", "")
        architect_specs = context.get("architect_output", "")
        
        # Create a prompt for the LLM
        prompt = self._create_backend_prompt(task_description, project_requirements, architect_specs)
        
        # Call the LLM
        llm_response = call_llm(self.llm_provider, prompt, "backend_developer_code_gen", model=getattr(self, 'llm_model', None))
        
        if not llm_response["success"]:
            return llm_response
        
        # Parse the LLM response to extract file paths and content
        files = self._parse_code_files(llm_response["data"])
        
        # Create or update files in the IDE
        created_files = []
        for file_path, content in files.items():
            # Check if file already exists
            existing_file = self.ide.get_file(file_path)
            if existing_file:
                # Update existing file
                file_metadata = self.ide.update_file(file_path, content, "Backend_Developer")
            else:
                # Create new file
                file_metadata = self.ide.create_file(file_path, content, "Backend_Developer")
            
            created_files.append({
                "path": file_path,
                "metadata": file_metadata
            })
        
        return {
            "success": True,
            "data": {
                "files": created_files,
                "raw_response": llm_response["data"]
            }
        }
    
    def _generate_frontend_code(self, task_description: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate frontend code.
        
        Args:
            task_description (str): Description of the task
            context (dict): Context information for code generation
            
        Returns:
            dict: Result of code generation
        """
        # Get project requirements, architect specs, and UI/UX specs from context
        project_requirements = context.get("pm_structured_requirements", "")
        architect_specs = context.get("architect_output", "")
        ui_ux_specs = context.get("ui_ux_specs", "")
        
        # Create a prompt for the LLM
        prompt = self._create_frontend_prompt(task_description, project_requirements, architect_specs, ui_ux_specs)
        
        # Call the LLM
        llm_response = call_llm(self.llm_provider, prompt, "frontend_developer_code_gen", model=getattr(self, 'llm_model', None))
        
        if not llm_response["success"]:
            return llm_response
        
        # Parse the LLM response to extract file paths and content
        files = self._parse_code_files(llm_response["data"])
        
        # Create or update files in the IDE
        created_files = []
        for file_path, content in files.items():
            # Check if file already exists
            existing_file = self.ide.get_file(file_path)
            if existing_file:
                # Update existing file
                file_metadata = self.ide.update_file(file_path, content, "Frontend_Developer")
            else:
                # Create new file
                file_metadata = self.ide.create_file(file_path, content, "Frontend_Developer")
            
            created_files.append({
                "path": file_path,
                "metadata": file_metadata
            })
        
        return {
            "success": True,
            "data": {
                "files": created_files,
                "raw_response": llm_response["data"]
            }
        }
    
    def _generate_ui_ux_specs(self, task_description: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate UI/UX specifications.
        
        Args:
            task_description (str): Description of the task
            context (dict): Context information for code generation
            
        Returns:
            dict: Result of UI/UX specification generation
        """
        # Get project requirements and architect specs from context
        project_requirements = context.get("pm_structured_requirements", "")
        architect_specs = context.get("architect_output", "")
        
        # Create a prompt for the LLM
        prompt = self._create_ui_ux_prompt(task_description, project_requirements, architect_specs)
        
        # Call the LLM
        llm_response = call_llm(self.llm_provider, prompt, "ui_ux_design_specs", model=getattr(self, 'llm_model', None))
        
        if not llm_response["success"]:
            logger.error(f"LLM call failed: {llm_response}")
            return llm_response
        
        # Create a UI/UX specs file
        file_path = "design/ui_ux_specs.md"
        
        # Check if file already exists
        existing_file = self.ide.get_file(file_path)
        if existing_file:
            # Update existing file with new content appended
            existing_content = existing_file["content"]
            new_content = f"{existing_content}\n\n## {task_description}\n\n{llm_response['data']}"
            file_metadata = self.ide.update_file(file_path, new_content, "UI_UX_Designer")
        else:
            # Create new file
            content = f"# UI/UX Design Specifications\n\n## {task_description}\n\n{llm_response['data']}"
            file_metadata = self.ide.create_file(file_path, content, "UI_UX_Designer")
        
        return {
            "success": True,
            "data": {
                "file": {
                    "path": file_path,
                    "metadata": file_metadata
                },
                "raw_response": llm_response["data"]
            }
        }
    
    def _create_backend_prompt(self, task_description: str, project_requirements: str, architect_specs: str) -> str:
        """
        Create a prompt for backend code generation.
        
        Args:
            task_description (str): Description of the task
            project_requirements (str): Project requirements
            architect_specs (str): Architect specifications
            
        Returns:
            str: Prompt for the LLM
        """
        # Get existing files in the project for context
        existing_files = self.ide.get_all_files()
        file_context = ""
        
        # Include relevant existing files in the context
        for file_path, content in existing_files.items():
            if file_path.endswith(".py") and "backend" in file_path.lower():
                file_context += f"\nExisting file: {file_path}\n```python\n{content}\n```\n"
        
        # Create the prompt
        prompt = f"""
You are a Backend Developer AI Agent working in a single IDE environment.
Your task is to generate Python code using the Flask framework for a specific task.

Project Context & Requirements:
---
{project_requirements}
---

System Architect Specifications:
---
{architect_specs}
---

Specific Task: {task_description}

Existing Project Files:
{file_context}

You will generate code that will be directly integrated into a codebase, not just displayed as text.
Follow these guidelines:

1. Generate complete, well-structured Python files with proper imports, classes, and functions.
2. Each file should be wrapped in a code block with the file path as the header:
   ```file:backend/app.py
   # Your code here
   ```
3. You can create multiple files if needed, each with its own code block and file path.
4. Ensure your code is consistent with existing files in the project.
5. Follow PEP 8 style guidelines and include comprehensive docstrings.
6. Use proper error handling and logging.
7. If you need to modify an existing file, include the entire file content with your changes.

Your code will be directly added to the project, so make it production-ready.
"""
        
        return prompt
    
    def _create_frontend_prompt(self, task_description: str, project_requirements: str, 
                               architect_specs: str, ui_ux_specs: str) -> str:
        """
        Create a prompt for frontend code generation.
        
        Args:
            task_description (str): Description of the task
            project_requirements (str): Project requirements
            architect_specs (str): Architect specifications
            ui_ux_specs (str): UI/UX specifications
            
        Returns:
            str: Prompt for the LLM
        """
        # Get existing files in the project for context
        existing_files = self.ide.get_all_files()
        file_context = ""
        
        # Include relevant existing files in the context
        for file_path, content in existing_files.items():
            if any(file_path.endswith(ext) for ext in [".js", ".jsx", ".ts", ".tsx", ".html", ".css"]):
                file_context += f"\nExisting file: {file_path}\n```\n{content}\n```\n"
        
        # Create the prompt
        prompt = f"""
You are a Frontend Developer AI Agent working in a single IDE environment.
Your task is to generate frontend code for a specific task.

Project Context & Requirements:
---
{project_requirements}
---

System Architect Specifications:
---
{architect_specs}
---

UI/UX Design Specifications:
---
{ui_ux_specs}
---

Specific Task: {task_description}

Existing Project Files:
{file_context}

You will generate code that will be directly integrated into a codebase, not just displayed as text.
Follow these guidelines:

1. Generate complete, well-structured frontend files with proper imports and components.
2. Each file should be wrapped in a code block with the file path as the header:
   ```file:frontend/src/components/Login.jsx
   // Your code here
   ```
3. You can create multiple files if needed, each with its own code block and file path.
4. Ensure your code is consistent with existing files in the project.
5. Follow modern frontend best practices and include comprehensive comments.
6. Use proper error handling and responsive design.
7. If you need to modify an existing file, include the entire file content with your changes.

Your code will be directly added to the project, so make it production-ready.
"""
        
        return prompt
    
    def _create_ui_ux_prompt(self, task_description: str, project_requirements: str, architect_specs: str) -> str:
        """
        Create a prompt for UI/UX specification generation.
        
        Args:
            task_description (str): Description of the task
            project_requirements (str): Project requirements
            architect_specs (str): Architect specifications
            
        Returns:
            str: Prompt for the LLM
        """
        # Get existing UI/UX specs if available
        existing_specs = ""
        ui_ux_file = self.ide.get_file("design/ui_ux_specs.md")
        if ui_ux_file:
            existing_specs = ui_ux_file["content"]
        
        # Create the prompt
        prompt = f"""
You are a UI/UX Designer AI Agent working in a single IDE environment.
Your task is to provide UI/UX design specifications for a specific task.

Project Context & Requirements:
---
{project_requirements}
---

System Architect Specifications:
---
{architect_specs}
---

Specific Task: {task_description}

Existing UI/UX Specifications:
---
{existing_specs}
---

You will generate UI/UX specifications that will be directly integrated into a design document.
Follow these guidelines:

1. Provide detailed UI/UX specifications in Markdown format.
2. Consider user flows, layout principles, color palette, typography, iconography, interaction design, and accessibility.
3. Be specific and provide concrete recommendations (e.g., exact color hex codes, font sizes).
4. Include mockup descriptions if relevant.
5. Ensure your specifications are consistent with existing design guidelines.
6. Do NOT generate HTML or CSS code. Focus on design guidelines and specifications.

Your specifications will be directly added to the project's design documentation.
"""
        
        return prompt
    
    def _parse_code_files(self, llm_response: str) -> Dict[str, str]:
        """
        Parse code files from an LLM response.
        
        Args:
            llm_response (str): The LLM response text
            
        Returns:
            dict: Dictionary mapping file paths to content
        """
        files = {}
        
        # Pattern to match code blocks with file paths
        # Matches both ```file:path/to/file.ext and ```path/to/file.ext formats
        pattern = r"```(?:file:)?([\w\/\.\-\_]+)\n(.*?)```"
        matches = re.finditer(pattern, llm_response, re.DOTALL)
        
        for match in matches:
            file_path = match.group(1).strip()
            content = match.group(2).strip()
            files[file_path] = content
        
        # If no files were found with the pattern, try to infer the file type and create a single file
        if not files:
            # Check if there's any code block
            code_block_pattern = r"```(\w+)?\n(.*?)```"
            code_matches = re.finditer(code_block_pattern, llm_response, re.DOTALL)
            
            for match in code_matches:
                lang = match.group(1) or "txt"
                content = match.group(2).strip()
                
                # Infer file path based on language and task
                if lang == "python":
                    file_path = "backend/generated_code.py"
                elif lang in ["javascript", "js"]:
                    file_path = "frontend/src/generated_code.js"
                elif lang == "html":
                    file_path = "frontend/src/generated_code.html"
                elif lang == "css":
                    file_path = "frontend/src/generated_code.css"
                else:
                    file_path = f"generated_code.{lang}"
                
                files[file_path] = content
                break
        
        # If still no files found, use the entire response as a single file
        if not files:
            files["generated_code.txt"] = llm_response
        
        return files