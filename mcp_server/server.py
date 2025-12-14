"""MCP server implementation using stdio protocol."""
import json
import sys
import asyncio
from typing import Any, Dict
from mcp_server.tools import TOOLS, TOOL_HANDLERS


class MCPServer:
    """MCP server that communicates via stdio."""
    
    def __init__(self):
        self.tools = {tool["name"]: tool for tool in TOOLS}
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an MCP request."""
        method = request.get("method")
        request_id = request.get("id")
        
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "task-management-server",
                        "version": "1.0.0"
                    }
                }
            }
        
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": list(self.tools.values())
                }
            }
        
        elif method == "tools/call":
            return await self.handle_tool_call(request, request_id)
        
        elif method == "notifications/initialized":
            # Notification, no response needed
            return None
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
    
    async def handle_tool_call(self, request: Dict[str, Any], request_id: Any) -> Dict[str, Any]:
        """Handle a tool call request."""
        params = request.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name not in TOOL_HANDLERS:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Tool not found: {tool_name}"
                }
            }
        
        try:
            handler = TOOL_HANDLERS[tool_name]
            
            # Map arguments to handler parameters
            if tool_name == "list_tasks":
                result = await handler(arguments.get("status"))
            elif tool_name == "get_task_by_id":
                result = await handler(arguments.get("id"))
            elif tool_name == "create_task":
                result = await handler(
                    title=arguments.get("title"),
                    description=arguments.get("description"),
                    status=arguments.get("status")
                )
            elif tool_name == "update_task_status":
                result = await handler(
                    task_id=arguments.get("id"),
                    status=arguments.get("status")
                )
            elif tool_name == "delete_task":
                result = await handler(arguments.get("id"))
            else:
                result = {"error": f"Unknown tool: {tool_name}"}
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2)
                        }
                    ]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32000,
                    "message": f"Tool execution error: {str(e)}"
                }
            }
    
    async def run(self):
        """Run the MCP server, reading from stdin and writing to stdout."""
        # Read requests from stdin
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            
            try:
                request = json.loads(line)
                response = await self.handle_request(request)
                if response is not None:  # Skip notifications
                    print(json.dumps(response), flush=True)
            except json.JSONDecodeError as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32700,
                        "message": f"Parse error: {str(e)}"
                    }
                }
                print(json.dumps(error_response), flush=True)
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32000,
                        "message": f"Server error: {str(e)}"
                    }
                }
                print(json.dumps(error_response), flush=True)


async def main():
    """Main entry point for MCP server."""
    server = MCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

