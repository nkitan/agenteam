"""
Helper module to load environment variables from a .env file.

Usage:
    import load_env
    load_env.load_dotenv()  # Call this at the beginning of your application
"""

import os
import logging

logger = logging.getLogger(__name__)

def load_dotenv(env_file=None):
    """
    Load environment variables from a .env file.
    
    Args:
        env_file (str, optional): Path to the .env file. If None, will look in the api_server directory.
        
    Returns:
        bool: True if the .env file was loaded successfully, False otherwise
    """
    if env_file is None:
        # Get the directory of this file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        env_file = os.path.join(current_dir, '.env')
    try:
        if not os.path.exists(env_file):
            logger.warning(f".env file not found at {env_file}")
            return False
            
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                    
                # Parse key-value pairs
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Remove quotes if present
                    if value and value[0] == value[-1] and value[0] in ('"', "'"):
                        value = value[1:-1]
                        
                    # Set environment variable
                    os.environ[key] = value
                    
        logger.info(f"Loaded environment variables from {env_file}")
        return True
        
    except Exception as e:
        logger.error(f"Error loading .env file: {str(e)}")
        return False

# Auto-load if this file is imported
if __name__ != '__main__':
    load_dotenv()