"""
Check if all required packages are installed.

Usage:
    python check_dependencies.py
"""

import importlib.util
import sys

def check_package(package_name):
    """
    Check if a package is installed.
    
    Args:
        package_name (str): Name of the package to check
        
    Returns:
        bool: True if the package is installed, False otherwise
    """
    spec = importlib.util.find_spec(package_name)
    return spec is not None

def main():
    """Check all required packages and print results."""
    required_packages = [
        "flask",
        "flask_cors",
        "requests"
    ]
    
    optional_packages = [
        "google.generativeai",
        "openai"
    ]
    
    missing_required = []
    missing_optional = []
    
    print("Checking required packages...")
    for package in required_packages:
        if check_package(package):
            print(f"✅ {package}")
        else:
            print(f"❌ {package}")
            missing_required.append(package)
    
    print("\nChecking optional packages (needed depending on LLM provider)...")
    for package in optional_packages:
        if check_package(package.split('.')[0]):
            print(f"✅ {package}")
        else:
            print(f"❌ {package}")
            missing_optional.append(package)
    
    if missing_required:
        print("\n⚠️ Missing required packages. Please install them with:")
        print(f"pip install {' '.join(missing_required)}")
    
    if missing_optional:
        print("\n⚠️ Missing optional packages. Install based on your LLM provider:")
        if "google.generativeai" in missing_optional:
            print("For Google Gemini: pip install google-generativeai")
        if "openai" in missing_optional:
            print("For OpenAI: pip install openai")
    
    if not missing_required and not missing_optional:
        print("\n✅ All packages are installed!")
    
    return len(missing_required) > 0

if __name__ == "__main__":
    sys.exit(main())