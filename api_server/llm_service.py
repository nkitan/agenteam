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
from typing import Dict, Any

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Default model names
DEFAULT_GEMINI_MODEL = "gemini-pro"
DEFAULT_OLLAMA_MODEL = "llama2"
DEFAULT_OPENAI_MODEL = "gpt-4"

# Default Ollama URL
DEFAULT_OLLAMA_URL = "http://localhost:11434"

def call_llm(provider: str, prompt_text: str, agent_stage_hint: str) -> Dict[str, Any]:
    """
    Call an LLM service with the given prompt.
    
    Args:
        provider (str): The LLM provider to use ("gemini", "ollama", or "openai")
        prompt_text (str): The prompt to send to the LLM
        agent_stage_hint (str): Hint about which agent/stage is making the call
                               (pm_stage_1, pm_stage_2, system_architect, 
                                backend_developer_code_gen, ui_ux_design_specs,
                                frontend_developer_code_gen)
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    logger.info(f"LLM call: provider={provider}, agent_stage={agent_stage_hint}")
    logger.debug(f"Prompt: {prompt_text}")
    
    try:
        if provider.lower() == "gemini":
            return _call_gemini(prompt_text)
        elif provider.lower() == "ollama":
            return _call_ollama(prompt_text)
        elif provider.lower() == "openai":
            return _call_openai(prompt_text)
        else:
            return {"success": False, "error": f"Unknown provider: {provider}"}
    except Exception as e:
        logger.error(f"Error calling LLM: {str(e)}", exc_info=True)
        return {"success": False, "error": f"Error calling LLM: {str(e)}"}

def _call_gemini(prompt_text: str) -> Dict[str, Any]:
    """
    Call the Google Gemini API.
    
    Args:
        prompt_text (str): The prompt to send to Gemini
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        import google.generativeai as genai
        
        # Get API key and model name from environment variables
        api_key = os.environ.get("GEMINI_API_KEY")
        model_name = os.environ.get("GEMINI_MODEL_NAME", DEFAULT_GEMINI_MODEL)
        
        if not api_key:
            return {"success": False, "error": "GEMINI_API_KEY environment variable not set"}
        
        # Configure the Gemini API
        genai.configure(api_key=api_key)
        
        # Get the model
        model = genai.GenerativeModel(model_name)
        
        # Generate content
        response = model.generate_content(prompt_text)
        
        # Extract the text from the response
        return {"success": True, "data": response.text}
    
    except ImportError:
        return {
            "success": False, 
            "error": "Google Generative AI package not installed. Run: pip install google-generativeai"
        }
    except Exception as e:
        return {"success": False, "error": f"Error calling Gemini API: {str(e)}"}

def _call_ollama(prompt_text: str) -> Dict[str, Any]:
    """
    Call the Ollama API.
    
    Args:
        prompt_text (str): The prompt to send to Ollama
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        # Get base URL and model name from environment variables
        base_url = os.environ.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
        model_name = os.environ.get("OLLAMA_MODEL_NAME", DEFAULT_OLLAMA_MODEL)
        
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

def _call_openai(prompt_text: str) -> Dict[str, Any]:
    """
    Call the OpenAI API.
    
    Args:
        prompt_text (str): The prompt to send to OpenAI
        
    Returns:
        dict: A dictionary with "success" (bool) and either "data" (str) or "error" (str)
    """
    try:
        import openai
        
        # Get API key and model name from environment variables
        api_key = os.environ.get("OPENAI_API_KEY")
        model_name = os.environ.get("OPENAI_MODEL_NAME", DEFAULT_OPENAI_MODEL)
        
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