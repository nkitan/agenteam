# VSCode Integration

This document describes the VSCode integration feature of the Multi-Agent AI Orchestration System.

## Overview

The VSCode integration allows you to use a full-featured VSCode instance in the browser (via code-server) to interact with the generated codebase. This provides a more powerful development environment with features like:

- File system navigation and manipulation
- Multiple file editing in tabs
- Code completion and syntax highlighting
- Git integration
- Terminal access

## Prerequisites

To use the VSCode integration, you need to have code-server installed:

```bash
npm install -g code-server
```

## Configuration

You can configure the VSCode integration using environment variables in the `.env` file:

```
# Enable VSCode integration
USE_VSCODE=true

# VSCode integration settings
CODE_SERVER_URL=http://localhost:8080
CODE_SERVER_PASSWORD=your_password_here
```

## Usage

### Starting the Server with VSCode Integration

When starting the server, you'll be prompted to enable VSCode integration if it's not already configured:

```bash
cd api_server
python app.py
```

If VSCode integration is enabled, the server will:
1. Check if code-server is running
2. Start code-server if it's not already running
3. Configure code-server to use the project directory

### Accessing VSCode

You can access the VSCode interface in two ways:

1. Through the main application:
   ```
   http://localhost:5000/vscode
   ```

2. Directly via the code-server URL:
   ```
   http://localhost:8080
   ```

### Features

#### File Editing

The VSCode interface provides a full-featured code editor with:
- Syntax highlighting
- Code completion
- Error checking
- Multiple tabs
- Split views

#### Terminal Access

You can use the integrated terminal to:
- Run commands
- Install dependencies
- Start servers
- Run tests

#### Git Integration

The VSCode interface includes Git integration:
- Initialize a repository
- Stage and commit changes
- View diffs
- Create branches
- Push to remote repositories

You can also initialize a Git repository through the API:
```
POST /api/vscode/git/init
```

#### Command Execution

You can execute commands in the VSCode terminal through the API:
```
POST /api/vscode/command
{
    "command": "npm install"
}
```

## API Endpoints

The following API endpoints are available for VSCode integration:

- `GET /api/vscode/url`: Get the URL of the VSCode instance
- `GET /vscode`: Redirect to the VSCode instance
- `POST /api/vscode/command`: Execute a command in the VSCode terminal
- `POST /api/vscode/git/init`: Initialize a Git repository in the project directory

## Troubleshooting

### Code-server Not Starting

If code-server fails to start:
1. Check if it's installed: `which code-server`
2. Check if the port is already in use: `lsof -i :8080`
3. Try starting code-server manually: `code-server --auth password --port 8080`

### Authentication Issues

If you're having trouble accessing the VSCode interface:
1. Check that the password in your `.env` file matches the one you're using
2. Try clearing your browser cookies
3. Check the code-server logs for authentication errors

### File System Permissions

If you're having trouble creating or editing files:
1. Check the permissions of the project directory
2. Make sure the user running the server has write access to the directory
3. Check the code-server logs for permission errors