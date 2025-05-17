"""
Package Manager module for the Multi-Agent AI Orchestration System.

This module provides functionality to manage dependencies for the generated project,
including creating and updating package configuration files for different languages.
"""

import os
import re
import json
import logging
import subprocess
from typing import Dict, List, Any, Optional, Tuple

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PackageManager:
    """
    Manages dependencies for the generated project.
    """
    
    def __init__(self, project_root: str = "generated_project"):
        """
        Initialize the package manager.
        
        Args:
            project_root (str): The root directory for the generated project
        """
        # Handle both absolute and relative paths
        if os.path.isabs(project_root):
            self.project_root = project_root
        else:
            # If it's a relative path, make it absolute
            self.project_root = os.path.abspath(project_root)
            
        logger.info(f"Package Manager initialized with project root: {self.project_root}")
    
    def analyze_dependencies(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Analyze the dependencies used in the project files.
        
        Args:
            files (dict): Dictionary mapping file paths to content
            
        Returns:
            dict: Dependency analysis results
        """
        results = {
            "python": {
                "imports": set(),
                "dependencies": set()
            },
            "javascript": {
                "imports": set(),
                "dependencies": set()
            },
            "html": {
                "scripts": set(),
                "stylesheets": set()
            }
        }
        
        # Analyze each file
        for file_path, content in files.items():
            file_type = self._get_file_type(file_path)
            
            if file_type == "python":
                self._analyze_python_dependencies(content, results["python"])
            elif file_type == "javascript":
                self._analyze_javascript_dependencies(content, results["javascript"])
            elif file_type == "html":
                self._analyze_html_dependencies(content, results["html"])
        
        # Convert sets to sorted lists for JSON serialization
        for lang in results:
            for key in results[lang]:
                results[lang][key] = sorted(list(results[lang][key]))
        
        return results
    
    def generate_package_files(self, dependencies: Dict[str, Any], files: Dict[str, str]) -> Dict[str, str]:
        """
        Generate package configuration files based on the dependencies.
        
        Args:
            dependencies (dict): Dependency analysis results
            files (dict): Dictionary mapping file paths to content
            
        Returns:
            dict: Generated package files
        """
        package_files = {}
        
        # Generate Python requirements.txt
        if dependencies["python"]["dependencies"]:
            requirements_txt = self._generate_requirements_txt(dependencies["python"]["dependencies"])
            package_files["requirements.txt"] = requirements_txt
        
        # Generate package.json for JavaScript
        if dependencies["javascript"]["dependencies"]:
            package_json = self._generate_package_json(dependencies["javascript"]["dependencies"], files)
            package_files["package.json"] = package_json
        
        return package_files
    
    def install_dependencies(self, package_files: Dict[str, str]) -> Dict[str, Any]:
        """
        Install the dependencies specified in the package files.
        
        Args:
            package_files (dict): Dictionary mapping package file paths to content
            
        Returns:
            dict: Installation results
        """
        results = {
            "success": True,
            "installed": [],
            "errors": []
        }
        
        # Create the project directory if it doesn't exist
        os.makedirs(self.project_root, exist_ok=True)
        
        # Write package files to disk
        for file_path, content in package_files.items():
            full_path = os.path.join(self.project_root, file_path)
            with open(full_path, 'w') as f:
                f.write(content)
        
        # Install Python dependencies
        if "requirements.txt" in package_files:
            try:
                requirements_path = os.path.join(self.project_root, "requirements.txt")
                # Create a virtual environment
                venv_path = os.path.join(self.project_root, "venv")
                subprocess.run(["python", "-m", "venv", venv_path], check=True)
                
                # Install dependencies
                if os.name == "nt":  # Windows
                    pip_path = os.path.join(venv_path, "Scripts", "pip")
                else:  # Unix/Linux/Mac
                    pip_path = os.path.join(venv_path, "bin", "pip")
                
                subprocess.run([pip_path, "install", "-r", requirements_path], check=True)
                
                results["installed"].append({
                    "type": "python",
                    "file": "requirements.txt",
                    "message": "Python dependencies installed successfully"
                })
            except subprocess.CalledProcessError as e:
                results["success"] = False
                results["errors"].append({
                    "type": "python",
                    "file": "requirements.txt",
                    "message": f"Error installing Python dependencies: {str(e)}"
                })
        
        # Install JavaScript dependencies
        if "package.json" in package_files:
            try:
                package_json_path = os.path.join(self.project_root, "package.json")
                
                # Install dependencies with npm
                subprocess.run(["npm", "install", "--prefix", self.project_root], check=True)
                
                results["installed"].append({
                    "type": "javascript",
                    "file": "package.json",
                    "message": "JavaScript dependencies installed successfully"
                })
            except subprocess.CalledProcessError as e:
                results["success"] = False
                results["errors"].append({
                    "type": "javascript",
                    "file": "package.json",
                    "message": f"Error installing JavaScript dependencies: {str(e)}"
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
    
    def _analyze_python_dependencies(self, content: str, results: Dict[str, set]) -> None:
        """
        Analyze Python dependencies in a file.
        
        Args:
            content (str): The content of the file
            results (dict): Dictionary to store the results
        """
        # Find import statements
        import_pattern = r'^import\s+(\w+)|^from\s+(\w+)\s+import'
        for match in re.finditer(import_pattern, content, re.MULTILINE):
            module = match.group(1) or match.group(2)
            if module:
                results["imports"].add(module)
                
                # Map standard library modules to pip packages
                if module not in ["os", "sys", "re", "json", "logging", "datetime", "time", 
                                 "math", "random", "collections", "itertools", "functools",
                                 "typing", "uuid", "subprocess", "shutil", "tempfile"]:
                    # Convert module name to package name (e.g., flask_cors -> Flask-Cors)
                    if module == "flask_cors":
                        results["dependencies"].add("Flask-Cors")
                    elif module == "flask_sqlalchemy":
                        results["dependencies"].add("Flask-SQLAlchemy")
                    elif module == "flask_migrate":
                        results["dependencies"].add("Flask-Migrate")
                    elif module == "flask_jwt_extended":
                        results["dependencies"].add("Flask-JWT-Extended")
                    elif module == "flask_restful":
                        results["dependencies"].add("Flask-RESTful")
                    elif module == "sqlalchemy":
                        results["dependencies"].add("SQLAlchemy")
                    elif module == "pytest":
                        results["dependencies"].add("pytest")
                    elif module == "requests":
                        results["dependencies"].add("requests")
                    elif module == "numpy":
                        results["dependencies"].add("numpy")
                    elif module == "pandas":
                        results["dependencies"].add("pandas")
                    elif module == "matplotlib":
                        results["dependencies"].add("matplotlib")
                    elif module == "flask":
                        results["dependencies"].add("Flask")
                    elif module == "django":
                        results["dependencies"].add("Django")
                    elif module == "fastapi":
                        results["dependencies"].add("fastapi")
                    elif module == "uvicorn":
                        results["dependencies"].add("uvicorn")
                    elif module == "pydantic":
                        results["dependencies"].add("pydantic")
                    elif module == "jinja2":
                        results["dependencies"].add("Jinja2")
                    elif module == "werkzeug":
                        results["dependencies"].add("Werkzeug")
                    elif module == "click":
                        results["dependencies"].add("click")
                    elif module == "itsdangerous":
                        results["dependencies"].add("itsdangerous")
                    elif module == "markupsafe":
                        results["dependencies"].add("MarkupSafe")
                    elif module == "dotenv":
                        results["dependencies"].add("python-dotenv")
                    elif module == "pytest":
                        results["dependencies"].add("pytest")
                    else:
                        # For other modules, use the module name as the package name
                        results["dependencies"].add(module)
    
    def _analyze_javascript_dependencies(self, content: str, results: Dict[str, set]) -> None:
        """
        Analyze JavaScript dependencies in a file.
        
        Args:
            content (str): The content of the file
            results (dict): Dictionary to store the results
        """
        # Find import statements
        import_pattern = r'import\s+.*?from\s+[\'"]([^\'"]*)[\'"](;|$)'
        for match in re.finditer(import_pattern, content):
            module = match.group(1)
            if module:
                # Skip relative imports
                if not module.startswith("."):
                    # Extract the package name (e.g., 'react' from 'react-dom')
                    package_name = module.split("/")[0]
                    results["imports"].add(package_name)
                    results["dependencies"].add(package_name)
        
        # Find require statements
        require_pattern = r'require\s*\(\s*[\'"]([^\'"]*)[\'"]\s*\)'
        for match in re.finditer(require_pattern, content):
            module = match.group(1)
            if module:
                # Skip relative imports
                if not module.startswith("."):
                    # Extract the package name (e.g., 'react' from 'react-dom')
                    package_name = module.split("/")[0]
                    results["imports"].add(package_name)
                    results["dependencies"].add(package_name)
    
    def _analyze_html_dependencies(self, content: str, results: Dict[str, set]) -> None:
        """
        Analyze HTML dependencies in a file.
        
        Args:
            content (str): The content of the file
            results (dict): Dictionary to store the results
        """
        # Find script tags
        script_pattern = r'<script[^>]*src\s*=\s*[\'"]([^\'"]*)[\'"][^>]*>'
        for match in re.finditer(script_pattern, content):
            src = match.group(1)
            if src:
                results["scripts"].add(src)
        
        # Find link tags for stylesheets
        link_pattern = r'<link[^>]*href\s*=\s*[\'"]([^\'"]*)[\'"][^>]*rel\s*=\s*[\'"]stylesheet[\'"][^>]*>'
        for match in re.finditer(link_pattern, content):
            href = match.group(1)
            if href:
                results["stylesheets"].add(href)
    
    def _generate_requirements_txt(self, dependencies: List[str]) -> str:
        """
        Generate a requirements.txt file for Python dependencies.
        
        Args:
            dependencies (list): List of Python dependencies
            
        Returns:
            str: Content of the requirements.txt file
        """
        # Add common dependencies if not already included
        common_deps = ["Flask", "Flask-Cors", "python-dotenv"]
        for dep in common_deps:
            if dep not in dependencies:
                dependencies.append(dep)
        
        # Sort dependencies
        dependencies.sort()
        
        # Generate the file content
        content = "# Python dependencies\n"
        for dep in dependencies:
            content += f"{dep}\n"
        
        return content
    
    def _generate_package_json(self, dependencies: List[str], files: Dict[str, str]) -> str:
        """
        Generate a package.json file for JavaScript dependencies.
        
        Args:
            dependencies (list): List of JavaScript dependencies
            files (dict): Dictionary mapping file paths to content
            
        Returns:
            str: Content of the package.json file
        """
        # Determine project name from files
        project_name = "generated-project"
        for file_path, content in files.items():
            if file_path == "README.md":
                # Extract project name from README.md
                match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
                if match:
                    project_name = match.group(1).strip().lower().replace(" ", "-")
                    break
        
        # Add common dependencies if not already included
        common_deps = ["react", "react-dom", "axios"]
        for dep in common_deps:
            if dep not in dependencies:
                dependencies.append(dep)
        
        # Sort dependencies
        dependencies.sort()
        
        # Create package.json object
        package_json = {
            "name": project_name,
            "version": "0.1.0",
            "description": "Generated project",
            "main": "index.js",
            "scripts": {
                "start": "react-scripts start",
                "build": "react-scripts build",
                "test": "react-scripts test",
                "eject": "react-scripts eject"
            },
            "dependencies": {},
            "devDependencies": {}
        }
        
        # Add dependencies
        for dep in dependencies:
            package_json["dependencies"][dep] = "^latest"
        
        # Add dev dependencies
        dev_deps = ["react-scripts", "eslint", "prettier"]
        for dep in dev_deps:
            package_json["devDependencies"][dep] = "^latest"
        
        # Convert to JSON string with pretty formatting
        return json.dumps(package_json, indent=2)