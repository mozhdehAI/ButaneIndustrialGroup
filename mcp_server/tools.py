"""MCP tool definitions and handlers."""
import json
import sys
from datetime import datetime
from typing import Any, Dict, Optional
from app.database import AsyncSessionLocal
from app.services.task_service import TaskService
from app.schemas import TaskCreate, TaskUpdate, TaskStatus


def serialize_task(task_response) -> Dict[str, Any]:
    """Serialize a task response to JSON-serializable dict."""
    task_dict = task_response.model_dump()
    # Convert datetime objects to ISO format strings
    for key, value in task_dict.items():
        if isinstance(value, datetime):
            task_dict[key] = value.isoformat()
    return task_dict


async def list_tasks(status: Optional[str] = None) -> Dict[str, Any]:
    """List all tasks, optionally filtered by status.
    
    Args:
        status: Optional status filter (pending, in_progress, done, cancelled)
    
    Returns:
        Dictionary with tasks list
    """
    try:
        async with AsyncSessionLocal() as db:
            service = TaskService(db)
            tasks = await service.get_all_tasks(status)
            return {
                "tasks": [serialize_task(task) for task in tasks],
                "total": len(tasks)
            }
    except Exception as e:
        import traceback
        error_msg = str(e)
        # Don't include full traceback in user-facing error, but log it
        return {
            "error": f"Failed to list tasks: {error_msg}",
            "tasks": [],
            "total": 0
        }


async def get_task_by_id(task_id: int) -> Dict[str, Any]:
    """Get a task by ID.
    
    Args:
        task_id: The ID of the task to retrieve
    
    Returns:
        Dictionary with task data or error message
    """
    try:
        async with AsyncSessionLocal() as db:
            service = TaskService(db)
            task = await service.get_task_by_id(task_id)
            return {"task": serialize_task(task)}
    except Exception as e:
        error_msg = str(e)
        if "not found" in error_msg.lower():
            return {"error": f"Task with id {task_id} not found"}
        return {"error": f"Failed to get task: {error_msg}"}


async def create_task(
    title: str,
    description: Optional[str] = None,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """Create a new task.
    
    Args:
        title: Task title (required)
        description: Task description (optional)
        status: Task status - pending, in_progress, done, cancelled (optional, defaults to pending)
    
    Returns:
        Dictionary with created task data or error message
    """
    try:
        async with AsyncSessionLocal() as db:
            service = TaskService(db)
            task_data = TaskCreate(
                title=title,
                description=description,
                status=TaskStatus(status) if status else TaskStatus.PENDING
            )
            task = await service.create_task(task_data)
            return {"task": serialize_task(task)}
    except ValueError as e:
        return {"error": f"Invalid input: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to create task: {str(e)}"}


async def update_task_status(task_id: int, status: str) -> Dict[str, Any]:
    """Update task status.
    
    Args:
        task_id: The ID of the task to update
        status: New status - pending, in_progress, done, cancelled
    
    Returns:
        Dictionary with updated task data or error message
    """
    try:
        async with AsyncSessionLocal() as db:
            service = TaskService(db)
            task_status = TaskStatus(status)
            update_data = TaskUpdate(status=task_status)
            task = await service.update_task(task_id, update_data)
            return {"task": serialize_task(task)}
    except ValueError as e:
        return {"error": f"Invalid status: {status}. Valid values are: pending, in_progress, done, cancelled"}
    except Exception as e:
        error_msg = str(e)
        if "not found" in error_msg.lower():
            return {"error": f"Task with id {task_id} not found"}
        return {"error": f"Failed to update task: {error_msg}"}


async def delete_task(task_id: int) -> Dict[str, Any]:
    """Delete a task.
    
    Args:
        task_id: The ID of the task to delete
    
    Returns:
        Dictionary with remaining tasks list or error message
    """
    try:
        async with AsyncSessionLocal() as db:
            service = TaskService(db)
            await service.delete_task(task_id)
            # Return updated list of tasks
            tasks = await service.get_all_tasks()
            return {
                "tasks": [serialize_task(task) for task in tasks],
                "total": len(tasks),
                "message": f"Task {task_id} deleted successfully"
            }
    except Exception as e:
        error_msg = str(e)
        if "not found" in error_msg.lower():
            return {"error": f"Task with id {task_id} not found"}
        return {"error": f"Failed to delete task: {error_msg}"}


# Tool definitions for MCP
TOOLS = [
    {
        "name": "list_tasks",
        "description": "List all tasks, optionally filtered by status",
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "done", "cancelled"],
                    "description": "Optional status filter"
                }
            }
        }
    },
    {
        "name": "get_task_by_id",
        "description": "Get a task by its ID",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "The ID of the task"
                }
            }
        }
    },
    {
        "name": "create_task",
        "description": "Create a new task",
        "inputSchema": {
            "type": "object",
            "required": ["title"],
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Task title"
                },
                "description": {
                    "type": "string",
                    "description": "Task description (optional)"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "done", "cancelled"],
                    "description": "Task status (optional, defaults to pending)"
                }
            }
        }
    },
    {
        "name": "update_task_status",
        "description": "Update the status of a task",
        "inputSchema": {
            "type": "object",
            "required": ["id", "status"],
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "The ID of the task to update"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "done", "cancelled"],
                    "description": "New status for the task"
                }
            }
        }
    },
    {
        "name": "delete_task",
        "description": "Delete a task by ID and return updated task list",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "The ID of the task to delete"
                }
            }
        }
    }
]

# Tool handler mapping
TOOL_HANDLERS = {
    "list_tasks": list_tasks,
    "get_task_by_id": get_task_by_id,
    "create_task": create_task,
    "update_task_status": update_task_status,
    "delete_task": delete_task,
}

