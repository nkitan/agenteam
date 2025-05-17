"""
This module provides a simple in-memory storage mechanism for sharing data
between different components of the application.

For the MVP, this uses a simple Python dictionary. Future versions will
implement more robust storage solutions like databases or specialized
memory-centric platforms.
"""

# --- Common logger setup (shared across the app) ---
from logging.handlers import RotatingFileHandler
import logging

LOG_FILE = 'agenteam.log'
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 10

_common_logger = None

def get_common_logger():
    global _common_logger
    if (_common_logger is None):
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

import os
try:
    import openmemory
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False

MCP_URL = os.environ.get('MCP_URL')
MCP_NAMESPACE = os.environ.get('MCP_NAMESPACE', 'agenteam')

class SharedMemory:
    """
    A simple class for storing and retrieving data in memory or via openmemory-mcp if configured.
    """
    
    def __init__(self):
        self._data = {}
        self._use_mcp = MCP_AVAILABLE and MCP_URL
        if self._use_mcp:
            self._mcp_client = openmemory.Client(MCP_URL)
            self._namespace = MCP_NAMESPACE
            logger.info(f"Using openmemory-mcp for shared memory: {MCP_URL} namespace={MCP_NAMESPACE}")
        else:
            logger.info("Using local in-memory shared memory.")

    def set_data(self, key, value):
        if self._use_mcp:
            self._mcp_client.set(f"{self._namespace}:{key}", value)
        else:
            self._data[key] = value

    def get_data(self, key, default=None):
        if self._use_mcp:
            val = self._mcp_client.get(f"{self._namespace}:{key}")
            return val if val is not None else default
        return self._data.get(key, default)

    def get_all_data(self):
        if self._use_mcp:
            # Not all MCP servers support listing all keys; fallback to local
            return {k: self.get_data(k) for k in self._data.keys()}
        return self._data.copy()

    def clear_data(self):
        if self._use_mcp:
            # Not all MCP servers support clear; fallback to local
            for k in list(self._data.keys()):
                self._mcp_client.delete(f"{self._namespace}:{k}")
        self._data.clear()
        
    def get_all_tasks_outputs(self, task_ids):
        """
        Get the outputs of multiple tasks by their IDs.
        
        Args:
            task_ids (list): List of task IDs
            
        Returns:
            dict: A dictionary mapping task IDs to their outputs
        """
        outputs = {}
        for task_id in task_ids:
            output_key = f"output_task_{task_id}"
            output = self.get_data(output_key)
            if output is not None:
                outputs[task_id] = output
        return outputs

# Create a singleton instance
memory = SharedMemory()