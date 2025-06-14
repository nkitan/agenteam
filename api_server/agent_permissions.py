"""
Agent Permissions module for the Multi-Agent AI Orchestration System.

This module defines the permissions for each agent in the system, controlling
which features and interfaces they can access.
"""

# Agent permission configuration
AGENT_PERMISSIONS = {
    # System Architect - simplified permissions to avoid panel issues
    "System_Architect": {
        "use_vscode": False,
        "use_mcp": False,
        "use_system_architect_panel": False,  # Changed to False since this panel isn't implemented
        "use_code_panel": False
    },
    
    # Backend Developer can use VSCode and MCP
    "Backend_Developer": {
        "use_vscode": True,
        "use_mcp": True,
        "use_system_architect_panel": False,
        "use_code_panel": True
    },
    
    # Frontend Developer can use VSCode and MCP
    "Frontend_Developer": {
        "use_vscode": True,
        "use_mcp": True,
        "use_system_architect_panel": False,
        "use_code_panel": True
    },
    
    # UI/UX Designer has limited permissions
    "UI_UX_Designer": {
        "use_vscode": False,
        "use_mcp": False,
        "use_system_architect_panel": False,
        "use_code_panel": True
    },
    
    # Project Manager has limited permissions
    "Project_Manager": {
        "use_vscode": False,
        "use_mcp": False,
        "use_system_architect_panel": False,
        "use_code_panel": False
    }
}

def get_agent_permissions(agent_name):
    """
    Get the permissions for a specific agent.
    
    Args:
        agent_name (str): The name of the agent
        
    Returns:
        dict: The permissions for the agent, or default permissions if not found
    """
    return AGENT_PERMISSIONS.get(agent_name, {
        "use_vscode": False,
        "use_mcp": False,
        "use_system_architect_panel": False,
        "use_code_panel": False
    })

def check_permission(agent_name, permission_key):
    """
    Check if an agent has a specific permission.
    
    Args:
        agent_name (str): The name of the agent
        permission_key (str): The permission key to check
        
    Returns:
        bool: True if the agent has the permission, False otherwise
    """
    permissions = get_agent_permissions(agent_name)
    return permissions.get(permission_key, False)