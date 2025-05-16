"""
This module contains the core orchestration logic for the multi-agent AI system.
It manages the workflow between the user, PM Agent, and System Architect Agent.
"""

import re
import logging
from typing import Dict, List, Any, Tuple

from agent_prompts import (
    PM_AGENT_PROMPT_STAGE_1_TEMPLATE,
    PM_AGENT_PROMPT_STAGE_2_TEMPLATE,
    SYSTEM_ARCHITECT_PROMPT_TEMPLATE
)
from llm_service import call_llm
from shared_memory import memory

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Valid agent names for dependency logging
VALID_AGENTS = [
    "UI_UX_Designer",
    "Backend_Developer",
    "Frontend_Developer"
]

class Orchestrator:
    """
    Orchestrates the workflow between the user, PM Agent, and System Architect Agent.
    """
    
    def __init__(self, llm_provider="gemini"):
        """
        Initialize the orchestrator.
        
        Args:
            llm_provider (str): The LLM provider to use ("gemini", "ollama", or "openai")
        """
        self.llm_provider = llm_provider
        logger.info(f"Orchestrator initialized with LLM provider: {llm_provider}")
    
    def process_initial_request(self, initial_request_text: str) -> Dict[str, Any]:
        """
        Process the initial project request from the user.
        
        Args:
            initial_request_text (str): The user's initial project request
            
        Returns:
            dict: A dictionary with the PM's questions or error information
        """
        logger.info("Processing initial request")
        
        # Store the initial request in shared memory
        memory.set_data("initial_request", initial_request_text)
        
        # Populate the PM Agent prompt with the initial request
        populated_prompt = PM_AGENT_PROMPT_STAGE_1_TEMPLATE.format(
            initial_user_request=initial_request_text
        )
        
        # Call the LLM service to get PM's questions
        logger.info("Generating PM questions")
        llm_response = call_llm(self.llm_provider, populated_prompt, "pm_stage_1")
        
        if not llm_response["success"]:
            logger.error(f"Error generating PM questions: {llm_response['error']}")
            return {
                "success": False,
                "error": llm_response["error"]
            }
        
        # Store PM's questions in shared memory
        pm_questions = llm_response["data"]
        memory.set_data("pm_questions", pm_questions)
        
        logger.info("PM questions generated successfully")
        return {
            "success": True,
            "data": {
                "pm_questions": pm_questions
            }
        }
    
    def process_user_answers(self, user_answers_text: str) -> Dict[str, Any]:
        """
        Process the user's answers to the PM's questions.
        
        Args:
            user_answers_text (str): The user's answers to PM's questions
            
        Returns:
            dict: A dictionary with the System Architect's design, dependencies, or error information
        """
        logger.info("Processing user answers")
        
        # Retrieve the initial request from shared memory
        initial_request = memory.get_data("initial_request", "")
        if not initial_request:
            logger.error("Initial request not found in shared memory")
            return {
                "success": False,
                "error": "Initial request not found. Please start a new project."
            }
        
        # Store user answers in shared memory
        memory.set_data("user_answers", user_answers_text)
        
        # Populate the PM Agent stage 2 prompt
        populated_prompt = PM_AGENT_PROMPT_STAGE_2_TEMPLATE.format(
            initial_user_request=initial_request,
            user_answers=user_answers_text
        )
        
        # Call the LLM service to get PM's structured requirements
        logger.info("Generating PM structured requirements")
        llm_response = call_llm(self.llm_provider, populated_prompt, "pm_stage_2")
        
        if not llm_response["success"]:
            logger.error(f"Error generating PM structured requirements: {llm_response['error']}")
            return {
                "success": False,
                "error": llm_response["error"]
            }
        
        # Store PM's structured requirements in shared memory
        pm_structured_requirements = llm_response["data"]
        memory.set_data("pm_structured_requirements", pm_structured_requirements)
        
        # Populate the System Architect prompt
        populated_prompt = SYSTEM_ARCHITECT_PROMPT_TEMPLATE.format(
            structured_requirements_from_pm=pm_structured_requirements
        )
        
        # Call the LLM service to get System Architect's design
        logger.info("Generating System Architect design")
        llm_response = call_llm(self.llm_provider, populated_prompt, "system_architect")
        
        if not llm_response["success"]:
            logger.error(f"Error generating System Architect design: {llm_response['error']}")
            return {
                "success": False,
                "error": llm_response["error"]
            }
        
        # Store the architect's output in shared memory
        architect_output = llm_response["data"]
        memory.set_data("architect_output", architect_output)
        
        # Parse dependencies from the architect's output
        dependencies = self._parse_dependencies(architect_output)
        
        # Store dependencies in shared memory
        memory.set_data("dependencies", dependencies)
        
        logger.info("System Architect design generated successfully")
        return {
            "success": True,
            "data": {
                "architect_output": architect_output,
                "dependencies": dependencies
            }
        }
    
    def _parse_dependencies(self, architect_output: str) -> List[str]:
        """
        Parse dependencies from the System Architect's output.
        
        Args:
            architect_output (str): The System Architect's design output
            
        Returns:
            list: List of dependency strings
        """
        dependencies = []
        
        # Find all lines starting with '@'
        for line in architect_output.split('\n'):
            line = line.strip()
            if line.startswith('@'):
                # Check if the dependency is for a valid agent
                is_valid = False
                for agent in VALID_AGENTS:
                    if line.startswith(f"@{agent}"):
                        is_valid = True
                        break
                
                if is_valid:
                    dependencies.append(line)
        
        logger.info(f"Parsed {len(dependencies)} dependencies from System Architect output")
        return dependencies
    
    def get_project_state(self) -> Dict[str, Any]:
        """
        Get the current state of the project.
        
        Returns:
            dict: A dictionary with the current project state
        """
        return {
            "initial_request": memory.get_data("initial_request", ""),
            "pm_questions": memory.get_data("pm_questions", ""),
            "user_answers": memory.get_data("user_answers", ""),
            "pm_structured_requirements": memory.get_data("pm_structured_requirements", ""),
            "architect_output": memory.get_data("architect_output", ""),
            "dependencies": memory.get_data("dependencies", [])
        }