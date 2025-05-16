"""
This module provides a simple in-memory storage mechanism for sharing data
between different components of the application.

For the MVP, this uses a simple Python dictionary. Future versions will
implement more robust storage solutions like databases or specialized
memory-centric platforms.
"""

class SharedMemory:
    """
    A simple class for storing and retrieving data in memory.
    Acts as a shared storage space for different components of the application.
    """
    
    def __init__(self):
        """Initialize an empty dictionary for data storage."""
        self._data = {}
    
    def set_data(self, key, value):
        """
        Store data with the specified key.
        
        Args:
            key (str): The key to associate with the value
            value (any): The value to store
        """
        self._data[key] = value
    
    def get_data(self, key, default=None):
        """
        Retrieve data associated with the specified key.
        
        Args:
            key (str): The key to look up
            default (any, optional): Value to return if key is not found
            
        Returns:
            The value associated with the key, or the default value if not found
        """
        return self._data.get(key, default)
    
    def get_all_data(self):
        """
        Get all stored data.
        
        Returns:
            dict: A copy of all stored data
        """
        return self._data.copy()
    
    def clear_data(self):
        """Clear all stored data."""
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