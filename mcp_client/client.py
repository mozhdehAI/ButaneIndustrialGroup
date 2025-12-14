"""MCP client with natural language interface."""
import json
import subprocess
import sys
from typing import Dict, Any, Optional
from mcp_client.nlp_router import NLPRouter
from mcp_client.formatter import format_result, format_error
from rich.console import Console
from rich.panel import Panel

console = Console()


class MCPClient:
    """MCP client that connects to server via stdio."""
    
    def __init__(self, server_command: list):
        """Initialize MCP client.
        
        Args:
            server_command: Command to start the MCP server (e.g., ["python", "-m", "mcp_server.server"])
        """
        self.server_command = server_command
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 0
        self.router = NLPRouter()
    
    def start(self):
        """Start the MCP server process."""
        try:
            self.process = subprocess.Popen(
                self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            # Initialize the connection
            self._send_request("initialize", {"protocolVersion": "2024-11-05"})
            response = self._read_response()
            if response and "error" not in response:
                # Send initialized notification
                notification = {
                    "jsonrpc": "2.0",
                    "method": "notifications/initialized"
                }
                if self.process and self.process.stdin:
                    self.process.stdin.write(json.dumps(notification) + "\n")
                    self.process.stdin.flush()
                console.print("[green]Connected to MCP server[/green]")
            else:
                console.print(f"[red]Failed to initialize: {response}[/red]")
        except Exception as e:
            console.print(f"[red]Failed to start MCP server: {str(e)}[/red]")
            sys.exit(1)
    
    def _send_request(self, method: str, params: Dict[str, Any] = None) -> int:
        """Send a request to the MCP server."""
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }
        if self.process and self.process.stdin:
            self.process.stdin.write(json.dumps(request) + "\n")
            self.process.stdin.flush()
        return self.request_id
    
    def _read_response(self) -> Optional[Dict[str, Any]]:
        """Read a response from the MCP server."""
        if not self.process or not self.process.stdout:
            return None
        
        try:
            line = self.process.stdout.readline()
            if not line:
                return None
            return json.loads(line.strip())
        except json.JSONDecodeError:
            return None
        except Exception as e:
            console.print(f"[red]Error reading response: {str(e)}[/red]")
            return None
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool."""
        request_id = self._send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })
        
        # Wait for response
        response = self._read_response()
        if not response:
            return {"error": "No response from server"}
        
        if response.get("id") != request_id:
            # Skip notifications and other responses
            return {"error": "Response ID mismatch"}
        
        if "error" in response:
            return {"error": response["error"].get("message", "Unknown error")}
        
        result = response.get("result", {})
        content = result.get("content", [])
        
        if content and len(content) > 0:
            text_content = content[0].get("text", "{}")
            try:
                return json.loads(text_content)
            except json.JSONDecodeError:
                return {"error": f"Invalid JSON response: {text_content}"}
        
        return {"error": "Empty response"}
    
    def process_natural_language(self, prompt: str) -> None:
        """Process a natural language prompt and execute the appropriate tool."""
        # Route prompt to tool
        route_result = self.router.route(prompt)
        tool_name = route_result.get("tool")
        arguments = route_result.get("arguments", {})
        
        if not tool_name:
            console.print("[red]Could not determine which tool to use. Please be more specific.[/red]")
            return
        
        # Call the tool
        result = self.call_tool(tool_name, arguments)
        
        # Format and display result
        format_result(result, tool_name)
    
    def stop(self):
        """Stop the MCP server process."""
        if self.process:
            self.process.terminate()
            self.process.wait()


def main():
    """Main entry point for MCP client."""
    console.print(Panel.fit(
        "[bold green]Task Management MCP Client[/bold green]\n"
        "Enter natural language commands to manage tasks.\n"
        "Examples:\n"
        "  - 'show me the list of tasks'\n"
        "  - 'create a new task with the title Buy groceries'\n"
        "  - 'set the status of task number 5 to done'\n"
        "  - 'delete task 3'\n"
        "\nType 'exit' or 'quit' to exit.",
        title="Welcome",
        border_style="blue"
    ))
    
    # Check for OpenAI API key
    from app.config import settings
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "your_openai_api_key_here":
        console.print("[yellow]Warning: OPENAI_API_KEY not set. Using simple pattern matching instead of NLP.[/yellow]")
    
    client = MCPClient(["python", "-m", "mcp_server.server"])
    
    try:
        client.start()
        
        while True:
            try:
                prompt = input("\n> ").strip()
                
                if not prompt:
                    continue
                
                if prompt.lower() in ["exit", "quit", "q"]:
                    break
                
                client.process_natural_language(prompt)
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
            except EOFError:
                break
    
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
    finally:
        client.stop()
        console.print("\n[green]Goodbye![/green]")


if __name__ == "__main__":
    main()

