"""Human-friendly output formatting."""
import json
from typing import Any, Dict, List
from rich.console import Console
from rich.table import Table
from rich.json import JSON
from rich.panel import Panel

console = Console()


def format_task_list(result: Dict[str, Any]) -> str:
    """Format a list of tasks as a table."""
    if "error" in result:
        return f"[red]Error: {result['error']}[/red]"
    
    tasks = result.get("tasks", [])
    total = result.get("total", 0)
    
    if not tasks:
        return "[yellow]No tasks found.[/yellow]"
    
    table = Table(title=f"Tasks (Total: {total})", show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan", width=6)
    table.add_column("Title", style="green", width=30)
    table.add_column("Status", style="yellow", width=15)
    table.add_column("Description", style="white", width=40)
    table.add_column("Created", style="blue", width=20)
    
    for task in tasks:
        table.add_row(
            str(task.get("id", "")),
            task.get("title", ""),
            task.get("status", ""),
            task.get("description", "") or "-",
            task.get("created_at", "")[:19] if task.get("created_at") else "-"
        )
    
    console.print(table)
    return ""


def format_task(result: Dict[str, Any]) -> str:
    """Format a single task."""
    if "error" in result:
        return f"[red]Error: {result['error']}[/red]"
    
    task = result.get("task", {})
    if not task:
        return "[yellow]No task data found.[/yellow]"
    
    panel_content = f"""
[bold]ID:[/bold] {task.get('id', 'N/A')}
[bold]Title:[/bold] {task.get('title', 'N/A')}
[bold]Status:[/bold] {task.get('status', 'N/A')}
[bold]Description:[/bold] {task.get('description', 'N/A') or 'None'}
[bold]Created:[/bold] {task.get('created_at', 'N/A')}
[bold]Updated:[/bold] {task.get('updated_at', 'N/A')}
"""
    
    console.print(Panel(panel_content, title="Task Details", border_style="green"))
    return ""


def format_result(result: Dict[str, Any], tool_name: str) -> str:
    """Format result based on tool name."""
    if "error" in result:
        console.print(f"[red]Error: {result['error']}[/red]")
        return ""
    
    if tool_name == "list_tasks" or tool_name == "delete_task":
        return format_task_list(result)
    elif tool_name == "get_task_by_id" or tool_name == "create_task" or tool_name == "update_task_status":
        return format_task(result)
    else:
        # Fallback to JSON formatting
        console.print(JSON(json.dumps(result, indent=2)))
        return ""


def format_error(error: str) -> str:
    """Format an error message."""
    console.print(f"[red]Error: {error}[/red]")
    return ""

