"""
MCP Client: Connect to Agora MCP via Remote SSE URL
Usage: python agora_mcp_sse_client.py [search query]
"""
import json
import os
import sys
from urllib import parse, request
from openai import OpenAI

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class AgoraMCPClient:
    """MCP Client for Agora via SSE"""

    def __init__(self, url):
        self.url = url.strip().strip("`").strip()
        self._id = 0
        self._sse_resp = None
        self._message_url = None
        self._pending = {}
        self._connect_sse()

    def _connect_sse(self):
        print(f"🔗 Connecting to {self.url}...")
        req = request.Request(self.url, headers={"Accept": "text/event-stream"}, method="GET")
        self._sse_resp = request.urlopen(req, timeout=120)
        self._wait_for_endpoint()
        print("✅ SSE Connected")

    def _wait_for_endpoint(self):
        while not self._message_url:
            event, data = self._read_event()
            if event == "endpoint" and data:
                self._message_url = parse.urljoin(self.url, data)
                print(f"📍 Message endpoint: {self._message_url}")

    def _read_event(self):
        event = "message"
        data_lines = []
        while True:
            raw = self._sse_resp.readline()
            if not raw:
                raise RuntimeError("Remote SSE stream closed")
            line = raw.decode("utf-8", errors="ignore").rstrip("\r\n")
            if line == "":
                if data_lines:
                    return event, "\n".join(data_lines)
                event = "message"
                data_lines = []
                continue
            if line.startswith(":"):
                continue
            if line.startswith("event:"):
                event = line[6:].strip()
                continue
            if line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
                continue

    def send(self, method, params={}):
        if not self._message_url:
            self._wait_for_endpoint()
        self._id += 1
        req_id = self._id
        body = json.dumps({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}, ensure_ascii=False).encode("utf-8")
        req = request.Request(
            self._message_url,
            data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
            method="POST",
        )
        with request.urlopen(req, timeout=60) as resp:
            if resp.status not in (200, 202):
                raise RuntimeError(f"Unexpected HTTP status: {resp.status}")
        if req_id in self._pending:
            msg = self._pending.pop(req_id)
        else:
            while True:
                event, data = self._read_event()
                if event == "endpoint" and data:
                    self._message_url = parse.urljoin(self.url, data)
                    continue
                if not data:
                    continue
                try:
                    msg = json.loads(data)
                except json.JSONDecodeError:
                    continue
                if msg.get("id") == req_id:
                    break
                if "id" in msg:
                    self._pending[msg["id"]] = msg
        if "error" in msg:
            raise RuntimeError(msg["error"]["message"])
        return msg["result"]

    def initialize(self):
        print("🔐 Initializing...")
        self.send("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "agora-mcp-sse-client", "version": "0.1.0"},
        })
        self.notify("notifications/initialized", {})
        print("✅ Initialized")

    def list_tools(self):
        return self.send("tools/list")["tools"]

    def call_tool(self, name, arguments={}):
        return self.send("tools/call", {"name": name, "arguments": arguments})

    def notify(self, method, params={}):
        if not self._message_url:
            self._wait_for_endpoint()
        body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params}, ensure_ascii=False).encode("utf-8")
        req = request.Request(
            self._message_url,
            data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
            method="POST",
        )
        with request.urlopen(req, timeout=60) as resp:
            if resp.status not in (200, 202):
                raise RuntimeError(f"Unexpected HTTP status for notification: {resp.status}")


def run_agora_search(query: str, api_key: str = None, base_url: str = "https://api.stepfun.com/v1",
                     model: str = "step-3.5-flash", tool_calls: int = 3):
    """Run Agora product search via MCP"""
    url = os.environ.get("AGORA_MCP_SSE_URL", "https://mcp.api-inference.modelscope.net/7580b34601a14c/sse")
    mcp = AgoraMCPClient(url)

    mcp.initialize()
    tools = mcp.list_tools()
    print(f"\n📦 Available tools: {[t['name'] for t in tools]}\n")

    if not api_key:
        # Direct search without AI
        search_tool = next((t for t in tools if 'search' in t['name'].lower()), None)
        if search_tool:
            print(f"🔍 Calling {search_tool['name']} with query: '{query}'")
            result = mcp.call_tool(search_tool['name'], {"q": query, "count": 5})
            print("\n📊 Search Results:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print("❌ No search tool found")
        return

    # With AI assistance
    llm = OpenAI(api_key=api_key, base_url=base_url)

    openai_tools = [
        {"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t.get("inputSchema", {"type": "object"})}}
        for t in tools
    ]

    messages = [
        {
            "role": "system",
            "content": f"You are a shopping assistant. Use Agora MCP tools to search for products. Call tools up to {tool_calls} times to find the best results. Respond in Chinese."
        },
        {
            "role": "user",
            "content": f"搜索产品: {query}\n\n请使用工具搜索相关产品，并给出推荐。"
        },
    ]

    tool_calls_made = 0
    for _ in range(8):
        resp = llm.chat.completions.create(
            model=model,
            messages=messages,
            tools=openai_tools,
        )
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content or ""
        for tc in msg.tool_calls:
            if tool_calls_made >= tool_calls:
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": "已达到搜索次数限制。请根据已有信息回答。",
                })
                continue
            args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            print(f"[MCP] {tc.function.name}({args})")
            try:
                result = mcp.call_tool(tc.function.name, args)
                # Format result for display
                if isinstance(result, dict):
                    if "content" in result:
                        result_text = result["content"]
                    elif "data" in result:
                        result_text = json.dumps(result["data"], ensure_ascii=False)
                    else:
                        result_text = json.dumps(result, ensure_ascii=False)
                else:
                    result_text = str(result)
                # Truncate if too long
                if len(result_text) > 5000:
                    result_text = result_text[:5000] + "...(truncated)"
            except Exception as e:
                result_text = f"Error: {str(e)}"
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result_text})
            tool_calls_made += 1
    return "达到最大迭代次数"


if __name__ == "__main__":
    # Get configuration from environment
    api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL") or os.environ.get("DEFAULT_BASE_URL") or "https://api.stepfun.com/v1"
    model = os.environ.get("OPENAI_MODEL") or os.environ.get("DEFAULT_MODEL") or "step-3.5-flash"

    # Get query from command line or use default
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "wireless headphones"

    run_agora_search(query, api_key, base_url, model)
