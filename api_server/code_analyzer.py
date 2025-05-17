"""
Code Analyzer module for the Multi-Agent AI Orchestration System.

This module provides functionality to analyze and lint code in the codebase,
helping to ensure code quality and consistency.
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

class CodeAnalyzer:
    """
    Analyzes and lints code in the codebase.
    """
    
    def __init__(self, project_root: str = "generated_project"):
        """
        Initialize the code analyzer.
        
        Args:
            project_root (str): The root directory for the generated project
        """
        # Handle both absolute and relative paths
        if os.path.isabs(project_root):
            self.project_root = project_root
        else:
            # If it's a relative path, make it absolute
            self.project_root = os.path.abspath(project_root)
            
        logger.info(f"Code Analyzer initialized with project root: {self.project_root}")
    
    def analyze_file(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Analyze a file for code quality issues.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Analysis results
        """
        # Determine the file type
        file_type = self._get_file_type(file_path)
        
        # Analyze based on file type
        if file_type == "python":
            return self._analyze_python(file_path, file_content)
        elif file_type == "javascript":
            return self._analyze_javascript(file_path, file_content)
        elif file_type == "html":
            return self._analyze_html(file_path, file_content)
        elif file_type == "css":
            return self._analyze_css(file_path, file_content)
        else:
            return {
                "file_path": file_path,
                "file_type": file_type,
                "issues": [],
                "metrics": {
                    "lines_of_code": len(file_content.split("\n")),
                    "characters": len(file_content)
                }
            }
    
    def analyze_project(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Analyze all files in the project.
        
        Args:
            files (dict): Dictionary mapping file paths to content
            
        Returns:
            dict: Analysis results for the entire project
        """
        results = {
            "files": {},
            "summary": {
                "total_files": len(files),
                "total_issues": 0,
                "issues_by_severity": {
                    "error": 0,
                    "warning": 0,
                    "info": 0
                },
                "issues_by_type": {}
            }
        }
        
        # Analyze each file
        for file_path, content in files.items():
            file_result = self.analyze_file(file_path, content)
            results["files"][file_path] = file_result
            
            # Update summary
            for issue in file_result.get("issues", []):
                results["summary"]["total_issues"] += 1
                severity = issue.get("severity", "info")
                results["summary"]["issues_by_severity"][severity] += 1
                
                issue_type = issue.get("type", "other")
                if issue_type not in results["summary"]["issues_by_type"]:
                    results["summary"]["issues_by_type"][issue_type] = 0
                results["summary"]["issues_by_type"][issue_type] += 1
        
        return results
    
    def lint_file(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Lint a file to find and fix code style issues.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Linting results, including fixed content if applicable
        """
        # Determine the file type
        file_type = self._get_file_type(file_path)
        
        # Lint based on file type
        if file_type == "python":
            return self._lint_python(file_path, file_content)
        elif file_type == "javascript":
            return self._lint_javascript(file_path, file_content)
        elif file_type == "html":
            return self._lint_html(file_path, file_content)
        elif file_type == "css":
            return self._lint_css(file_path, file_content)
        else:
            return {
                "file_path": file_path,
                "file_type": file_type,
                "fixed_content": file_content,
                "changes_made": False,
                "issues_fixed": []
            }
    
    def lint_project(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Lint all files in the project.
        
        Args:
            files (dict): Dictionary mapping file paths to content
            
        Returns:
            dict: Linting results for the entire project
        """
        results = {
            "files": {},
            "summary": {
                "total_files": len(files),
                "files_changed": 0,
                "total_issues_fixed": 0
            }
        }
        
        # Lint each file
        for file_path, content in files.items():
            file_result = self.lint_file(file_path, content)
            results["files"][file_path] = file_result
            
            # Update summary
            if file_result.get("changes_made", False):
                results["summary"]["files_changed"] += 1
                results["summary"]["total_issues_fixed"] += len(file_result.get("issues_fixed", []))
        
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
    
    def _analyze_python(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Analyze a Python file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Analysis results
        """
        issues = []
        
        # Check for common issues
        
        # 1. Check for missing docstrings
        if not re.search(r'""".*?"""', file_content, re.DOTALL):
            issues.append({
                "line": 1,
                "column": 1,
                "type": "missing_docstring",
                "severity": "warning",
                "message": "Missing module docstring"
            })
        
        # 2. Check for long lines
        for i, line in enumerate(file_content.split("\n")):
            if len(line) > 100:
                issues.append({
                    "line": i + 1,
                    "column": 101,
                    "type": "line_too_long",
                    "severity": "warning",
                    "message": f"Line too long ({len(line)} > 100 characters)"
                })
        
        # 3. Check for unused imports
        import_pattern = r'^import\s+(\w+)|^from\s+(\w+)\s+import'
        imports = []
        for match in re.finditer(import_pattern, file_content, re.MULTILINE):
            module = match.group(1) or match.group(2)
            if module and module not in file_content[match.end():]:
                issues.append({
                    "line": file_content[:match.start()].count("\n") + 1,
                    "column": match.start() - file_content.rfind("\n", 0, match.start()),
                    "type": "unused_import",
                    "severity": "warning",
                    "message": f"Unused import: {module}"
                })
        
        # Calculate metrics
        lines_of_code = len(file_content.split("\n"))
        comment_lines = len(re.findall(r'^\s*#.*$', file_content, re.MULTILINE))
        docstring_lines = sum(len(match.group(0).split("\n")) for match in re.finditer(r'""".*?"""', file_content, re.DOTALL))
        blank_lines = len(re.findall(r'^\s*$', file_content, re.MULTILINE))
        code_lines = lines_of_code - comment_lines - docstring_lines - blank_lines
        
        # Count functions and classes
        functions = len(re.findall(r'^\s*def\s+\w+\s*\(', file_content, re.MULTILINE))
        classes = len(re.findall(r'^\s*class\s+\w+\s*(\(|:)', file_content, re.MULTILINE))
        
        return {
            "file_path": file_path,
            "file_type": "python",
            "issues": issues,
            "metrics": {
                "lines_of_code": lines_of_code,
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "docstring_lines": docstring_lines,
                "blank_lines": blank_lines,
                "functions": functions,
                "classes": classes
            }
        }
    
    def _analyze_javascript(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Analyze a JavaScript file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Analysis results
        """
        issues = []
        
        # Check for common issues
        
        # 1. Check for console.log statements
        for match in re.finditer(r'console\.log\(', file_content):
            issues.append({
                "line": file_content[:match.start()].count("\n") + 1,
                "column": match.start() - file_content.rfind("\n", 0, match.start()),
                "type": "console_log",
                "severity": "warning",
                "message": "Unexpected console.log statement"
            })
        
        # 2. Check for long lines
        for i, line in enumerate(file_content.split("\n")):
            if len(line) > 100:
                issues.append({
                    "line": i + 1,
                    "column": 101,
                    "type": "line_too_long",
                    "severity": "warning",
                    "message": f"Line too long ({len(line)} > 100 characters)"
                })
        
        # 3. Check for var usage (prefer let/const)
        for match in re.finditer(r'\bvar\s+', file_content):
            issues.append({
                "line": file_content[:match.start()].count("\n") + 1,
                "column": match.start() - file_content.rfind("\n", 0, match.start()),
                "type": "var_usage",
                "severity": "warning",
                "message": "Use 'let' or 'const' instead of 'var'"
            })
        
        # Calculate metrics
        lines_of_code = len(file_content.split("\n"))
        comment_lines = len(re.findall(r'^\s*//.*$', file_content, re.MULTILINE))
        comment_lines += sum(len(match.group(0).split("\n")) for match in re.finditer(r'/\*.*?\*/', file_content, re.DOTALL))
        blank_lines = len(re.findall(r'^\s*$', file_content, re.MULTILINE))
        code_lines = lines_of_code - comment_lines - blank_lines
        
        # Count functions and classes
        functions = len(re.findall(r'function\s+\w+\s*\(', file_content))
        functions += len(re.findall(r'const\s+\w+\s*=\s*function', file_content))
        functions += len(re.findall(r'const\s+\w+\s*=\s*\(.*?\)\s*=>', file_content))
        classes = len(re.findall(r'class\s+\w+', file_content))
        
        return {
            "file_path": file_path,
            "file_type": "javascript",
            "issues": issues,
            "metrics": {
                "lines_of_code": lines_of_code,
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "blank_lines": blank_lines,
                "functions": functions,
                "classes": classes
            }
        }
    
    def _analyze_html(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Analyze an HTML file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Analysis results
        """
        issues = []
        
        # Check for common issues
        
        # 1. Check for missing doctype
        if not re.search(r'<!DOCTYPE\s+html>', file_content, re.IGNORECASE):
            issues.append({
                "line": 1,
                "column": 1,
                "type": "missing_doctype",
                "severity": "warning",
                "message": "Missing DOCTYPE declaration"
            })
        
        # 2. Check for missing lang attribute
        if not re.search(r'<html[^>]*\s+lang\s*=', file_content, re.IGNORECASE):
            issues.append({
                "line": file_content.find("<html") + 1 if "<html" in file_content else 1,
                "column": 1,
                "type": "missing_lang",
                "severity": "warning",
                "message": "Missing lang attribute on html element"
            })
        
        # 3. Check for missing alt attributes on images
        for match in re.finditer(r'<img[^>]*>', file_content):
            img_tag = match.group(0)
            if not re.search(r'\s+alt\s*=', img_tag):
                issues.append({
                    "line": file_content[:match.start()].count("\n") + 1,
                    "column": match.start() - file_content.rfind("\n", 0, match.start()),
                    "type": "missing_alt",
                    "severity": "warning",
                    "message": "Missing alt attribute on img element"
                })
        
        # Calculate metrics
        lines_of_code = len(file_content.split("\n"))
        comment_lines = sum(len(match.group(0).split("\n")) for match in re.finditer(r'<!--.*?-->', file_content, re.DOTALL))
        blank_lines = len(re.findall(r'^\s*$', file_content, re.MULTILINE))
        code_lines = lines_of_code - comment_lines - blank_lines
        
        # Count elements
        elements = len(re.findall(r'<[a-zA-Z][^>]*>', file_content))
        
        return {
            "file_path": file_path,
            "file_type": "html",
            "issues": issues,
            "metrics": {
                "lines_of_code": lines_of_code,
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "blank_lines": blank_lines,
                "elements": elements
            }
        }
    
    def _analyze_css(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Analyze a CSS file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Analysis results
        """
        issues = []
        
        # Check for common issues
        
        # 1. Check for !important usage
        for match in re.finditer(r'!important', file_content):
            issues.append({
                "line": file_content[:match.start()].count("\n") + 1,
                "column": match.start() - file_content.rfind("\n", 0, match.start()),
                "type": "important_usage",
                "severity": "warning",
                "message": "Avoid using !important"
            })
        
        # 2. Check for long lines
        for i, line in enumerate(file_content.split("\n")):
            if len(line) > 100:
                issues.append({
                    "line": i + 1,
                    "column": 101,
                    "type": "line_too_long",
                    "severity": "warning",
                    "message": f"Line too long ({len(line)} > 100 characters)"
                })
        
        # Calculate metrics
        lines_of_code = len(file_content.split("\n"))
        comment_lines = sum(len(match.group(0).split("\n")) for match in re.finditer(r'/\*.*?\*/', file_content, re.DOTALL))
        blank_lines = len(re.findall(r'^\s*$', file_content, re.MULTILINE))
        code_lines = lines_of_code - comment_lines - blank_lines
        
        # Count selectors and properties
        selectors = len(re.findall(r'[^}]*{', file_content))
        properties = len(re.findall(r':[^;]+;', file_content))
        
        return {
            "file_path": file_path,
            "file_type": "css",
            "issues": issues,
            "metrics": {
                "lines_of_code": lines_of_code,
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "blank_lines": blank_lines,
                "selectors": selectors,
                "properties": properties
            }
        }
    
    def _lint_python(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Lint a Python file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Linting results
        """
        fixed_content = file_content
        issues_fixed = []
        changes_made = False
        
        # 1. Fix missing docstrings
        if not re.search(r'""".*?"""', fixed_content, re.DOTALL):
            module_name = os.path.splitext(os.path.basename(file_path))[0]
            docstring = f'"""\n{module_name.replace("_", " ").title()} module.\n\nThis module provides functionality for {module_name.replace("_", " ")}.\n"""\n\n'
            fixed_content = docstring + fixed_content
            issues_fixed.append({
                "type": "missing_docstring",
                "message": "Added module docstring"
            })
            changes_made = True
        
        # 2. Fix long lines
        lines = fixed_content.split("\n")
        for i, line in enumerate(lines):
            if len(line) > 100:
                # Try to break the line at a sensible point
                if "=" in line:
                    # Break at assignment
                    parts = line.split("=", 1)
                    lines[i] = parts[0].rstrip() + "="
                    lines.insert(i + 1, "    " + parts[1].lstrip())
                    issues_fixed.append({
                        "type": "line_too_long",
                        "message": f"Fixed long line at line {i + 1}"
                    })
                    changes_made = True
                elif "," in line:
                    # Break at comma
                    last_comma = line.rfind(",", 0, 100)
                    if last_comma > 0:
                        lines[i] = line[:last_comma + 1]
                        lines.insert(i + 1, "    " + line[last_comma + 1:].lstrip())
                        issues_fixed.append({
                            "type": "line_too_long",
                            "message": f"Fixed long line at line {i + 1}"
                        })
                        changes_made = True
        
        if changes_made:
            fixed_content = "\n".join(lines)
        
        return {
            "file_path": file_path,
            "file_type": "python",
            "fixed_content": fixed_content,
            "changes_made": changes_made,
            "issues_fixed": issues_fixed
        }
    
    def _lint_javascript(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Lint a JavaScript file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Linting results
        """
        fixed_content = file_content
        issues_fixed = []
        changes_made = False
        
        # 1. Fix console.log statements
        if re.search(r'console\.log\(', fixed_content):
            fixed_content = re.sub(r'console\.log\((.*?)\);', r'// console.log(\1);', fixed_content)
            issues_fixed.append({
                "type": "console_log",
                "message": "Commented out console.log statements"
            })
            changes_made = True
        
        # 2. Fix var usage
        if re.search(r'\bvar\s+', fixed_content):
            fixed_content = re.sub(r'\bvar\s+', 'const ', fixed_content)
            issues_fixed.append({
                "type": "var_usage",
                "message": "Replaced 'var' with 'const'"
            })
            changes_made = True
        
        # 3. Fix long lines
        lines = fixed_content.split("\n")
        for i, line in enumerate(lines):
            if len(line) > 100:
                # Try to break the line at a sensible point
                if "=" in line:
                    # Break at assignment
                    parts = line.split("=", 1)
                    lines[i] = parts[0].rstrip() + "="
                    lines.insert(i + 1, "  " + parts[1].lstrip())
                    issues_fixed.append({
                        "type": "line_too_long",
                        "message": f"Fixed long line at line {i + 1}"
                    })
                    changes_made = True
                elif "," in line:
                    # Break at comma
                    last_comma = line.rfind(",", 0, 100)
                    if last_comma > 0:
                        lines[i] = line[:last_comma + 1]
                        lines.insert(i + 1, "  " + line[last_comma + 1:].lstrip())
                        issues_fixed.append({
                            "type": "line_too_long",
                            "message": f"Fixed long line at line {i + 1}"
                        })
                        changes_made = True
        
        if changes_made:
            fixed_content = "\n".join(lines)
        
        return {
            "file_path": file_path,
            "file_type": "javascript",
            "fixed_content": fixed_content,
            "changes_made": changes_made,
            "issues_fixed": issues_fixed
        }
    
    def _lint_html(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Lint an HTML file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Linting results
        """
        fixed_content = file_content
        issues_fixed = []
        changes_made = False
        
        # 1. Fix missing doctype
        if not re.search(r'<!DOCTYPE\s+html>', fixed_content, re.IGNORECASE):
            fixed_content = "<!DOCTYPE html>\n" + fixed_content
            issues_fixed.append({
                "type": "missing_doctype",
                "message": "Added DOCTYPE declaration"
            })
            changes_made = True
        
        # 2. Fix missing lang attribute
        html_tag_pattern = r'<html([^>]*)>'
        html_tag_match = re.search(html_tag_pattern, fixed_content, re.IGNORECASE)
        if html_tag_match and not re.search(r'\s+lang\s*=', html_tag_match.group(1)):
            fixed_content = re.sub(html_tag_pattern, r'<html\1 lang="en">', fixed_content, flags=re.IGNORECASE)
            issues_fixed.append({
                "type": "missing_lang",
                "message": "Added lang attribute to html element"
            })
            changes_made = True
        
        # 3. Fix missing alt attributes on images
        for match in re.finditer(r'<img([^>]*)>', fixed_content):
            img_tag = match.group(0)
            img_attrs = match.group(1)
            if not re.search(r'\s+alt\s*=', img_attrs):
                # Try to infer alt text from src attribute
                src_match = re.search(r'\s+src\s*=\s*["\']([^"\']*)["\']', img_attrs)
                alt_text = "Image"
                if src_match:
                    src = src_match.group(1)
                    # Extract filename without extension
                    filename = os.path.splitext(os.path.basename(src))[0]
                    # Convert to title case and replace underscores/hyphens with spaces
                    alt_text = re.sub(r'[_-]', ' ', filename).title()
                
                fixed_img_tag = img_tag.replace('<img', f'<img alt="{alt_text}"')
                fixed_content = fixed_content.replace(img_tag, fixed_img_tag)
                issues_fixed.append({
                    "type": "missing_alt",
                    "message": f"Added alt attribute to img element: '{alt_text}'"
                })
                changes_made = True
        
        return {
            "file_path": file_path,
            "file_type": "html",
            "fixed_content": fixed_content,
            "changes_made": changes_made,
            "issues_fixed": issues_fixed
        }
    
    def _lint_css(self, file_path: str, file_content: str) -> Dict[str, Any]:
        """
        Lint a CSS file.
        
        Args:
            file_path (str): The path to the file
            file_content (str): The content of the file
            
        Returns:
            dict: Linting results
        """
        fixed_content = file_content
        issues_fixed = []
        changes_made = False
        
        # 1. Fix !important usage
        if re.search(r'!important', fixed_content):
            fixed_content = re.sub(r'!important', '/* !important */', fixed_content)
            issues_fixed.append({
                "type": "important_usage",
                "message": "Removed !important declarations"
            })
            changes_made = True
        
        # 2. Fix long lines
        lines = fixed_content.split("\n")
        for i, line in enumerate(lines):
            if len(line) > 100:
                # Try to break the line at a sensible point
                if ":" in line:
                    # Break at property
                    parts = line.split(":", 1)
                    lines[i] = parts[0].rstrip() + ":"
                    lines.insert(i + 1, "  " + parts[1].lstrip())
                    issues_fixed.append({
                        "type": "line_too_long",
                        "message": f"Fixed long line at line {i + 1}"
                    })
                    changes_made = True
                elif ";" in line:
                    # Break at semicolon
                    last_semicolon = line.rfind(";", 0, 100)
                    if last_semicolon > 0:
                        lines[i] = line[:last_semicolon + 1]
                        lines.insert(i + 1, line[last_semicolon + 1:].lstrip())
                        issues_fixed.append({
                            "type": "line_too_long",
                            "message": f"Fixed long line at line {i + 1}"
                        })
                        changes_made = True
        
        if changes_made:
            fixed_content = "\n".join(lines)
        
        return {
            "file_path": file_path,
            "file_type": "css",
            "fixed_content": fixed_content,
            "changes_made": changes_made,
            "issues_fixed": issues_fixed
        }