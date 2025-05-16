"""
This module stores prompt templates for different AI agents in the system.
"""

# Project Manager Agent - Stage 1 (Initial Questions)
PM_AGENT_PROMPT_STAGE_1_TEMPLATE = """
You are a Project Manager AI Agent. User request:
---
{initial_user_request}
---
Generate 2-3 concise clarifying questions for the user about their project's core goal, target users, and essential features. Output *only* the numbered questions.
Your clarifying questions:
"""

# Project Manager Agent - Stage 2 (Requirements Analysis)
PM_AGENT_PROMPT_STAGE_2_TEMPLATE = """
You are a Project Manager AI Agent. Initial request:
---
{initial_user_request}
---
User's Answers:
---
{user_answers}
---
Synthesize this. Identify 1-2 high-level risks. Generate "Structured Project Requirements Text" for the System Architect AI.
It MUST include: Project Name, Scale (e.g., Small, Medium), Application Type (e.g., Web, Mobile), Key Features (2-3 bullet points from user input), PM Guidelines (1-2 brief points), PM's Risk Assessment (1-2 risks).
Format:
---
Project: [Derived project name]
Scale: [e.g., Small team]
Application Type: [e.g., Web Application]
Key Features:
- [Feature 1]
- [Feature 2]
PM Guidelines:
- [Guideline 1]
PM's Risk Assessment:
- [Risk 1]
---
"""

# System Architect Agent
SYSTEM_ARCHITECT_PROMPT_TEMPLATE = """
You are a System Architect AI. Design a system based on these PM requirements:
---
{structured_requirements_from_pm}
---
Produce the following, keeping it concise for an MVP:
1. Technology Stack Recommendations: (e.g., Backend: Python/Flask, DB: SQLite)
2. Data Flow Description: (1-2 key flows, brief text)
3. Dependencies on Other Agents: (`@<AGENT_NAME> - <REQUIREMENT>`. List 1-2 if applicable.)
Valid Agent Names for V1 dependency logging: `["UI_UX_Designer", "Backend_Developer", "Frontend_Developer"]`
Output:
"""