import sys
import json
import urllib.request
import urllib.error

# Update these two values before running
SERVER_URL = "https://YOUR-HF-USERNAME-vault-mcp.hf.space"
API_TOKEN  = "YOUR_MCP_API_TOKEN_HERE"

def call_tool(tool_name, arguments):
    url = f"{SERVER_URL}/tools/{tool_name}"
    payload = json.dumps(arguments).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_TOKEN}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.reason}"}
    except urllib.error.URLError as e:
        return {"error": f"Connection failed: {str(e.reason)}"}
    except Exception as e:
        return {"error": str(e)}

def send(obj):
    line = json.dumps(obj)
    sys.stdout.write(line + "\n")
    sys.stdout.flush()

def handle(message):
    method = message.get("method", "")
    msg_id = message.get("id")

    if method == "initialize":
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "my-vault", "version": "1.0.0"},
            },
        })

    elif method == "tools/list":
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "tools": [
                    {
                        "name": "search_vault",
                        "description": "Search all markdown notes in the vault for a query. Returns matching notes with snippets.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string", "description": "Search query"},
                                "max_results": {"type": "integer", "default": 5},
                            },
                            "required": ["query"],
                        },
                    },
                    {
                        "name": "get_note",
                        "description": "Fetch the full content of a specific vault note by name.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "note_name": {"type": "string", "description": "Note name"},
                            },
                            "required": ["note_name"],
                        },
                    },
                    {
                        "name": "get_linked_notes",
                        "description": "Fetch a note and all notes it links to via wikilinks.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "note_name": {"type": "string"},
                                "depth": {"type": "integer", "default": 1},
                            },
                            "required": ["note_name"],
                        },
                    },
                    {
                        "name": "list_recent_updates",
                        "description": "List vault notes modified in the last N days.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "days": {"type": "integer", "default": 7},
                            },
                            "required": [],
                        },
                    },
                ]
            },
        })

    elif method == "tools/call":
        params    = message.get("params", {})
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})
        result    = call_tool(tool_name, arguments)
        send({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result, indent=2)}]
            },
        })

    elif method.startswith("notifications/"):
        pass

    else:
        if msg_id is not None:
            send({
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            })

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
            handle(message)
        except json.JSONDecodeError:
            pass
        except Exception as e:
            sys.stderr.write(f"Error: {str(e)}\n")
            sys.stderr.flush()

if __name__ == "__main__":
    main()
