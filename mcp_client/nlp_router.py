"""Natural language to MCP tool mapping using OpenAI."""
import json
import re
from typing import Dict, Any, Optional
from openai import OpenAI
from app.config import settings


class NLPRouter:
    """Routes natural language prompts to MCP tools."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.tools = [
            {
                "name": "list_tasks",
                "description": "List all tasks, optionally filtered by status. Use when user asks to see tasks, list tasks, show tasks, etc.",
                "parameters": {
                    "status": "optional status filter: pending, in_progress, done, cancelled"
                }
            },
            {
                "name": "get_task_by_id",
                "description": "Get a specific task by its ID number. Use when user asks about a specific task by number or ID.",
                "parameters": {
                    "id": "the task ID number (extract from phrases like 'task 5', 'task number 5', 'task #5', 'task with id 5')"
                }
            },
            {
                "name": "create_task",
                "description": "Create a new task. Use when user wants to add, create, make, or generate a new task.",
                "parameters": {
                    "title": "the task title (required)",
                    "description": "optional task description",
                    "status": "optional status: pending, in_progress, done, cancelled (defaults to pending)"
                }
            },
            {
                "name": "update_task_status",
                "description": "Update the status of a task. Use when user wants to change, set, update, or mark a task's status.",
                "parameters": {
                    "id": "the task ID number",
                    "status": "new status: pending, in_progress, done, cancelled"
                }
            },
            {
                "name": "delete_task",
                "description": "Delete a task by ID. Use when user wants to remove, delete, or cancel a task.",
                "parameters": {
                    "id": "the task ID number to delete"
                }
            }
        ]
    
    def route(self, prompt: str) -> Dict[str, Any]:
        """Route a natural language prompt to an MCP tool with parameters."""
        if not self.client:
            # Fallback to simple pattern matching if no OpenAI API key
            return self._pattern_match(prompt)
        
        try:
            # Use OpenAI to interpret the prompt
            system_prompt = """You are a tool router that interprets user requests and maps them to task management tools.
            
Available tools:
1. list_tasks - List all tasks (optional status filter)
2. get_task_by_id - Get a task by ID
3. create_task - Create a new task (requires title)
4. update_task_status - Update task status (requires id and status)
5. delete_task - Delete a task (requires id)

Extract the tool name and parameters from the user's request. Return a JSON object with:
- tool: the tool name
- arguments: a dictionary of parameters

Examples:
- "show me tasks" -> {"tool": "list_tasks", "arguments": {}}
- "show pending tasks" -> {"tool": "list_tasks", "arguments": {"status": "pending"}}
- "get task 5" -> {"tool": "get_task_by_id", "arguments": {"id": 5}}
- "create task 'Buy groceries'" -> {"tool": "create_task", "arguments": {"title": "Buy groceries"}}
- "set task 5 to done" -> {"tool": "update_task_status", "arguments": {"id": 5, "status": "done"}}
- "delete task 3" -> {"tool": "delete_task", "arguments": {"id": 3}}
"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )
            
            content = response.choices[0].message.content.strip()
            
            # Try to parse JSON from response
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            result = json.loads(content)
            return {
                "tool": result.get("tool"),
                "arguments": result.get("arguments", {})
            }
        except Exception as e:
            # Fallback to pattern matching on error
            return self._pattern_match(prompt)
    
    def _pattern_match(self, prompt: str) -> Dict[str, Any]:
        """Simple pattern matching fallback."""
        prompt_lower = prompt.lower()
        
        # List tasks
        if any(word in prompt_lower for word in ["list", "show", "display", "get all", "all tasks"]):
            status = None
            for s in ["pending", "in_progress", "done", "cancelled"]:
                if s in prompt_lower:
                    status = s
                    break
            return {"tool": "list_tasks", "arguments": {"status": status} if status else {}}
        
        # Get task by ID
        if any(word in prompt_lower for word in ["get task", "show task", "task number", "task #"]):
            numbers = re.findall(r'\d+', prompt)
            if numbers:
                return {"tool": "get_task_by_id", "arguments": {"id": int(numbers[0])}}
        
        # Create task
        if any(word in prompt_lower for word in ["create", "add", "new task", "make task"]):
            # Extract title (simple approach)
            title = "New Task"  # Default title
            title_match = re.search(r"['\"]([^'\"]+)['\"]", prompt)
            if title_match:
                title = title_match.group(1)
            else:
                # Try to extract after keywords
                for keyword in ["title", "with title", "named"]:
                    if keyword in prompt_lower:
                        parts = prompt_lower.split(keyword, 1)
                        if len(parts) > 1:
                            title = parts[1].strip().strip('"').strip("'")
                            break
            
            return {"tool": "create_task", "arguments": {"title": title}}
        
        # Update status
        if any(word in prompt_lower for word in ["set", "update", "change", "mark"]):
            numbers = re.findall(r'\d+', prompt)
            status = None
            for s in ["pending", "in_progress", "done", "cancelled"]:
                if s in prompt_lower:
                    status = s
                    break
            
            if numbers and status:
                return {"tool": "update_task_status", "arguments": {"id": int(numbers[0]), "status": status}}
        
        # Delete task
        if any(word in prompt_lower for word in ["delete", "remove"]):
            numbers = re.findall(r'\d+', prompt)
            if numbers:
                return {"tool": "delete_task", "arguments": {"id": int(numbers[0])}}
        
        # Default to list
        return {"tool": "list_tasks", "arguments": {}}

