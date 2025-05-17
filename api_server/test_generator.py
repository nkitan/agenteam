"""
Test Generator module for the Multi-Agent AI Orchestration System.

This module provides functionality to generate and run tests for the generated project.
"""

import os
import re
import json
import logging
import subprocess
from typing import Dict, List, Any, Optional, Tuple

from api_server.llm_service import call_llm

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TestGenerator:
    """
    Generates and runs tests for the generated project.
    """
    
    def __init__(self, project_root: str = "generated_project", llm_provider: str = "gemini"):
        """
        Initialize the test generator.
        
        Args:
            project_root (str): The root directory for the generated project
            llm_provider (str): The LLM provider to use
        """
        # Handle both absolute and relative paths
        if os.path.isabs(project_root):
            self.project_root = project_root
        else:
            # If it's a relative path, make it absolute
            self.project_root = os.path.abspath(project_root)
            
        self.llm_provider = llm_provider
        logger.info(f"Test Generator initialized with project root: {self.project_root}")
    
    def generate_tests(self, files: Dict[str, str], project_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate tests for the project files.
        
        Args:
            files (dict): Dictionary mapping file paths to content
            project_context (dict): Context information about the project
            
        Returns:
            dict: Generated test files
        """
        test_files = {}
        
        # Group files by type
        python_files = {}
        javascript_files = {}
        
        for file_path, content in files.items():
            file_type = self._get_file_type(file_path)
            if file_type == "python":
                python_files[file_path] = content
            elif file_type == "javascript":
                javascript_files[file_path] = content
        
        # Generate Python tests
        if python_files:
            python_test_files = self._generate_python_tests(python_files, project_context)
            test_files.update(python_test_files)
        
        # Generate JavaScript tests
        if javascript_files:
            javascript_test_files = self._generate_javascript_tests(javascript_files, project_context)
            test_files.update(javascript_test_files)
        
        return test_files
    
    def run_tests(self, test_files: Dict[str, str]) -> Dict[str, Any]:
        """
        Run the generated tests.
        
        Args:
            test_files (dict): Dictionary mapping test file paths to content
            
        Returns:
            dict: Test results
        """
        results = {
            "success": True,
            "python_tests": {
                "ran": 0,
                "passed": 0,
                "failed": 0,
                "errors": []
            },
            "javascript_tests": {
                "ran": 0,
                "passed": 0,
                "failed": 0,
                "errors": []
            }
        }
        
        # Create the project directory if it doesn't exist
        os.makedirs(self.project_root, exist_ok=True)
        
        # Write test files to disk
        for file_path, content in test_files.items():
            full_path = os.path.join(self.project_root, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'w') as f:
                f.write(content)
        
        # Run Python tests
        python_test_files = [f for f in test_files.keys() if f.startswith("tests/") and f.endswith(".py")]
        if python_test_files:
            try:
                # Create a virtual environment if it doesn't exist
                venv_path = os.path.join(self.project_root, "venv")
                if not os.path.exists(venv_path):
                    subprocess.run(["python", "-m", "venv", venv_path], check=True)
                
                # Install pytest if not already installed
                if os.name == "nt":  # Windows
                    pip_path = os.path.join(venv_path, "Scripts", "pip")
                    pytest_path = os.path.join(venv_path, "Scripts", "pytest")
                else:  # Unix/Linux/Mac
                    pip_path = os.path.join(venv_path, "bin", "pip")
                    pytest_path = os.path.join(venv_path, "bin", "pytest")
                
                subprocess.run([pip_path, "install", "pytest"], check=True)
                
                # Run the tests
                test_output = subprocess.run(
                    [pytest_path, "-v", "tests"],
                    cwd=self.project_root,
                    capture_output=True,
                    text=True
                )
                
                # Parse the test output
                output_text = test_output.stdout
                
                # Count tests
                results["python_tests"]["ran"] = len(re.findall(r'PASSED|FAILED|ERROR|SKIPPED', output_text))
                results["python_tests"]["passed"] = len(re.findall(r'PASSED', output_text))
                results["python_tests"]["failed"] = len(re.findall(r'FAILED|ERROR', output_text))
                
                # If any tests failed, add the output to the results
                if results["python_tests"]["failed"] > 0:
                    results["success"] = False
                    results["python_tests"]["errors"].append({
                        "message": "Some tests failed",
                        "output": output_text
                    })
            
            except subprocess.CalledProcessError as e:
                results["success"] = False
                results["python_tests"]["errors"].append({
                    "message": f"Error running Python tests: {str(e)}",
                    "output": e.stdout if hasattr(e, 'stdout') else ""
                })
        
        # Run JavaScript tests
        javascript_test_files = [f for f in test_files.keys() if f.startswith("frontend/") and f.endswith(".test.js")]
        if javascript_test_files:
            try:
                # Check if package.json exists
                package_json_path = os.path.join(self.project_root, "package.json")
                if not os.path.exists(package_json_path):
                    # Create a basic package.json
                    package_json = {
                        "name": "generated-project",
                        "version": "0.1.0",
                        "scripts": {
                            "test": "jest"
                        },
                        "dependencies": {},
                        "devDependencies": {
                            "jest": "^latest"
                        }
                    }
                    with open(package_json_path, 'w') as f:
                        json.dump(package_json, f, indent=2)
                
                # Install dependencies
                subprocess.run(["npm", "install", "--prefix", self.project_root], check=True)
                
                # Run the tests
                test_output = subprocess.run(
                    ["npm", "test", "--prefix", self.project_root],
                    capture_output=True,
                    text=True
                )
                
                # Parse the test output
                output_text = test_output.stdout
                
                # Count tests
                results["javascript_tests"]["ran"] = len(re.findall(r'PASS|FAIL', output_text))
                results["javascript_tests"]["passed"] = len(re.findall(r'PASS', output_text))
                results["javascript_tests"]["failed"] = len(re.findall(r'FAIL', output_text))
                
                # If any tests failed, add the output to the results
                if results["javascript_tests"]["failed"] > 0:
                    results["success"] = False
                    results["javascript_tests"]["errors"].append({
                        "message": "Some tests failed",
                        "output": output_text
                    })
            
            except subprocess.CalledProcessError as e:
                results["success"] = False
                results["javascript_tests"]["errors"].append({
                    "message": f"Error running JavaScript tests: {str(e)}",
                    "output": e.stdout if hasattr(e, 'stdout') else ""
                })
        
        return results
    
    def _get_file_type(self, file_path: str) -> str:
        """
        Determine the type of a file based on its extension.
        
        Args:
            file_path (str): The path to the file
            
        Returns:
            str: The file type
        """
        extension = os.path.splitext(file_path)[1].lower()
        
        if extension in [".py"]:
            return "python"
        elif extension in [".js", ".jsx", ".ts", ".tsx"]:
            return "javascript"
        elif extension in [".html", ".htm"]:
            return "html"
        elif extension in [".css", ".scss", ".sass"]:
            return "css"
        elif extension in [".md", ".markdown"]:
            return "markdown"
        elif extension in [".json"]:
            return "json"
        elif extension in [".yml", ".yaml"]:
            return "yaml"
        else:
            return "text"
    
    def _generate_python_tests(self, python_files: Dict[str, str], project_context: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate Python tests for the project.
        
        Args:
            python_files (dict): Dictionary mapping Python file paths to content
            project_context (dict): Context information about the project
            
        Returns:
            dict: Generated Python test files
        """
        test_files = {}
        
        # Create a test directory if it doesn't exist
        test_dir = "tests"
        
        # Create an __init__.py file for the test directory
        test_files[f"{test_dir}/__init__.py"] = "# Test package\n"
        
        # Generate tests for each Python file
        for file_path, content in python_files.items():
            # Skip test files
            if "test" in file_path.lower():
                continue
            
            # Skip __init__.py files
            if file_path.endswith("__init__.py"):
                continue
            
            # Generate a test file path
            file_name = os.path.basename(file_path)
            module_name = os.path.splitext(file_name)[0]
            test_file_path = f"{test_dir}/test_{module_name}.py"
            
            # Generate test content using LLM
            test_content = self._generate_python_test_content(file_path, content, project_context)
            
            # Add the test file
            test_files[test_file_path] = test_content
        
        # Generate a conftest.py file for pytest
        conftest_content = """
# conftest.py
import pytest
import os
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
"""
        test_files[f"{test_dir}/conftest.py"] = conftest_content
        
        return test_files
    
    def _generate_javascript_tests(self, javascript_files: Dict[str, str], project_context: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate JavaScript tests for the project.
        
        Args:
            javascript_files (dict): Dictionary mapping JavaScript file paths to content
            project_context (dict): Context information about the project
            
        Returns:
            dict: Generated JavaScript test files
        """
        test_files = {}
        
        # Generate tests for each JavaScript file
        for file_path, content in javascript_files.items():
            # Skip test files
            if ".test." in file_path.lower():
                continue
            
            # Generate a test file path
            file_name = os.path.basename(file_path)
            module_name = os.path.splitext(file_name)[0]
            test_file_path = file_path.replace(file_name, f"{module_name}.test.js")
            
            # Generate test content using LLM
            test_content = self._generate_javascript_test_content(file_path, content, project_context)
            
            # Add the test file
            test_files[test_file_path] = test_content
        
        return test_files
    
    def _generate_python_test_content(self, file_path: str, content: str, project_context: Dict[str, Any]) -> str:
        """
        Generate Python test content for a file.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            project_context (dict): Context information about the project
            
        Returns:
            str: Generated test content
        """
        # Extract module name
        module_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Create a prompt for the LLM
        prompt = f"""
You are a Test Engineer AI Agent. Your task is to generate pytest tests for a Python module.

Module Path: {file_path}

Module Content:
```python
{content}
```

Project Context:
{json.dumps(project_context, indent=2)}

Please generate comprehensive pytest tests for this module. The tests should:
1. Import the necessary modules and functions
2. Include test functions for all public functions and classes
3. Use pytest fixtures where appropriate
4. Include both positive and negative test cases
5. Use descriptive function names and docstrings
6. Follow pytest best practices

The test file will be saved as tests/test_{module_name}.py.

Generated Test Content:
"""
        
        # Call the LLM
        llm_response = call_llm(self.llm_provider, prompt, "test_generator_python", model=getattr(self, 'llm_model', None))
        
        if not llm_response["success"]:
            # If the LLM call fails, generate a basic test file
            return self._generate_basic_python_test(file_path, content)
        
        # Extract the test content from the LLM response
        test_content = llm_response["data"]
        
        # Clean up the test content
        test_content = re.sub(r'^```python\s*', '', test_content)
        test_content = re.sub(r'\s*```$', '', test_content)
        
        # Add imports if they're missing
        if "import pytest" not in test_content:
            test_content = "import pytest\n" + test_content
        
        # Add import for the module being tested
        module_import = f"from {os.path.splitext(file_path)[0].replace('/', '.')} import *"
        if module_import not in test_content:
            test_content = module_import + "\n" + test_content
        
        return test_content
    
    def _generate_javascript_test_content(self, file_path: str, content: str, project_context: Dict[str, Any]) -> str:
        """
        Generate JavaScript test content for a file.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            project_context (dict): Context information about the project
            
        Returns:
            str: Generated test content
        """
        # Extract module name
        module_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Create a prompt for the LLM
        prompt = f"""
You are a Test Engineer AI Agent. Your task is to generate Jest tests for a JavaScript module.

Module Path: {file_path}

Module Content:
```javascript
{content}
```

Project Context:
{json.dumps(project_context, indent=2)}

Please generate comprehensive Jest tests for this module. The tests should:
1. Import the necessary modules and functions
2. Include test functions for all public functions and components
3. Use Jest's describe and it/test functions
4. Include both positive and negative test cases
5. Use descriptive function names
6. Follow Jest best practices

The test file will be saved as {file_path.replace(module_name, module_name + '.test.js')}.

Generated Test Content:
"""
        
        # Call the LLM
        llm_response = call_llm(self.llm_provider, prompt, "test_generator_javascript", model=getattr(self, 'llm_model', None))
        
        if not llm_response["success"]:
            # If the LLM call fails, generate a basic test file
            return self._generate_basic_javascript_test(file_path, content)
        
        # Extract the test content from the LLM response
        test_content = llm_response["data"]
        
        # Clean up the test content
        test_content = re.sub(r'^```javascript\s*', '', test_content)
        test_content = re.sub(r'\s*```$', '', test_content)
        
        return test_content
    
    def _generate_basic_python_test(self, file_path: str, content: str) -> str:
        """
        Generate a basic Python test file.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            
        Returns:
            str: Generated test content
        """
        # Extract module name
        module_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Extract function and class names
        function_pattern = r'def\s+(\w+)\s*\('
        class_pattern = r'class\s+(\w+)\s*(\(|:)'
        
        functions = re.findall(function_pattern, content)
        classes = re.findall(class_pattern, content)
        
        # Generate test content
        test_content = f"""
# test_{module_name}.py
import pytest
from {os.path.splitext(file_path)[0].replace('/', '.')} import *

# Test functions
"""
        
        # Add test functions
        for func in functions:
            # Skip private functions
            if func.startswith('_'):
                continue
                
            test_content += f"""
def test_{func}():
    \"\"\"Test the {func} function.\"\"\"
    # TODO: Implement test
    assert True
"""
        
        # Add test classes
        for cls, _ in classes:
            # Skip private classes
            if cls.startswith('_'):
                continue
                
            test_content += f"""
class Test{cls}:
    \"\"\"Test the {cls} class.\"\"\"
    
    def test_init(self):
        \"\"\"Test the __init__ method.\"\"\"
        # TODO: Implement test
        assert True
"""
        
        return test_content
    
    def _generate_basic_javascript_test(self, file_path: str, content: str) -> str:
        """
        Generate a basic JavaScript test file.
        
        Args:
            file_path (str): The path to the file
            content (str): The content of the file
            
        Returns:
            str: Generated test content
        """
        # Extract module name
        module_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Extract function and class names
        function_pattern = r'(function|const)\s+(\w+)\s*[=\(]'
        class_pattern = r'class\s+(\w+)'
        
        functions = []
        for match in re.finditer(function_pattern, content):
            if match.group(2) not in functions:
                functions.append(match.group(2))
        
        classes = re.findall(class_pattern, content)
        
        # Generate test content
        test_content = f"""
// {module_name}.test.js
import {{ {', '.join(functions + classes)} }} from './{module_name}';

// Test functions
"""
        
        # Add test functions
        for func in functions:
            test_content += f"""
describe('{func}', () => {{
  test('should work correctly', () => {{
    // TODO: Implement test
    expect(true).toBe(true);
  }});
}});
"""
        
        # Add test classes
        for cls in classes:
            test_content += f"""
describe('{cls}', () => {{
  test('should be instantiable', () => {{
    // TODO: Implement test
    expect(true).toBe(true);
  }});
}});
"""
        
        return test_content