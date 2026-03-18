"""
MCP Client: Connect to agora-mcp via stdio
Usage: python agora_mcp_stdio_client.py
"""
import json
import sys
import os
import subprocess
import asyncio
from openai import OpenAI

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class StdioMCPClient:
    """MCP client that communicates via stdio with a subprocess"""

    def __init__(self, command: list):
        self.command = command
        self.process = None
        self._id = 0
        self._pending = {}

    def start(self):
        """Start the MCP server process"""
        self.process = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=0
        )

    def send(self, method: str, params: dict = None):
        """Send a JSON-RPC request"""
        if not self.process:
            raise RuntimeError("Process not started")

        self._id += 1
        req_id = self._id
        request_data = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
        }
        if params:
            request_data["params"] = params

        # Send request
        message = json.dumps(request_data) + "\n"
        self.process.stdin.write(message)
        self.process.stdin.flush()

        # Read response
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError("Process ended")
            try:
                response = json.loads(line.strip())
                if response.get("id") == req_id:
                    if "error" in response:
                        raise RuntimeError(response["error"])
                    return response.get("result")
                # Handle other responses
                if "id" in response:
                    self._pending[response["id"]] = response
            except json.JSONDecodeError:
                continue

    def initialize(self):
        """Initialize the MCP connection"""
        self.send("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "agora-stdio-client", "version": "0.1.0"},
        })
        self.send("notifications/initialized")

    def list_tools(self):
        """List available tools"""
        result = self.send("tools/list")
        return result.get("tools", [])

    def call_tool(self, name: str, arguments: dict = None):
        """Call a tool"""
        result = self.send("tools/call", {
            "name": name,
            "arguments": arguments or {}
        })
        return result


def run_agora_search(query: str, api_key: str, base_url: str = "https://api.stepfun.com/v1",
                     model: str = "step-3.5-flash"):
    """Run Agora product search via MCP stdio"""
    # Try to find agora-mcp executable
    possible_commands = [
        ["python", "-m", "agora_mcp"],
        ["agora-mcp"],
        ["python", "-c", "from agora_mcp import mcp; mcp.run()"],
    ]

    client = None
    for cmd in possible_commands:
        try:
            print(f"🔧 Trying command: {' '.join(cmd)}")
            client = StdioMCPClient(cmd)
            client.start()
            client.initialize()
            print("✅ Connected to agora-mcp")
            break
        except Exception as e:
            print(f"❌ Failed: {e}")
            if client and client.process:
                client.process.terminate()
            client = None

    if not client:
        print("\n❌ Could not connect to agora-mcp server.")
        print("\nPlease ensure agora-mcp is installed:")
        print("  pip install agora-mcp")
        print("\nOr use the ModelScope SSE URL if available.")
        return

    try:
        # List available tools
        tools = client.list_tools()
        print(f"\n📦 Available tools: {[t['name'] for t in tools]}")

        # Find search tool
        search_tool = None
        for tool in tools:
            if 'search' in tool['name'].lower():
                search_tool = tool
                break

        if not search_tool:
            print("❌ No search tool found")
            return

        print(f"\n🔍 Searching for: '{query}'")

        # Call search tool
        result = client.call_tool(search_tool['name'], {"q": query, "count": 5})

        print("\n📊 Search Results:")
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # If we have API key, ask AI to analyze
        if api_key:
            print("\n🤖 AI Analysis:")
            llm = OpenAI(api_key=api_key, base_url=base_url)

            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful shopping assistant. Analyze the product search results and provide recommendations in Chinese."
                },
                {
                    "role": "user",
                    "content": f"用户搜索: {query}\n\n搜索结果:\n{json.dumps(result, indent=2, ensure_ascii=False)}\n\n请分析这些产品并给出推荐。"
                }
            ]

            resp = llm.chat.completions.create(
                model=model,
                messages=messages
            )

            print(resp.choices[0].message.content)

    finally:
        if client and client.process:
            client.process.terminate()


if __name__ == "__main__":
    # Get configuration from environment
    api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL") or os.environ.get("DEFAULT_BASE_URL") or "https://api.stepfun.com/v1"
    model = os.environ.get("OPENAI_MODEL") or os.environ.get("DEFAULT_MODEL") or "step-3.5-flash"

    # Get query from command line or use default
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "wireless headphones"

    run_agora_search(query, api_key, base_url, model)
