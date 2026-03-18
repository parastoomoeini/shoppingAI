"""
MCP Client for Shopping Agent
使用真正的MCP web_reader获取实时网页数据
"""
import subprocess
import json
import sys


class MCPClient:
    """简单的MCP客户端，通过stdio与MCP服务器通信"""

    def __init__(self, server_command=None):
        """
        初始化MCP客户端

        Args:
            server_command: MCP服务器启动命令 (list)
        """
        if server_command is None:
            # 默认使用npx运行MCP web reader服务器
            server_command = ["npx", "-y", "@executeautomation/web-mcp"]

        self.server_command = server_command
        self.process = None

    def start(self):
        """启动MCP服务器"""
        try:
            self.process = subprocess.Popen(
                self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            # 初始化握手
            self._send_request({
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "shopping-agent",
                        "version": "1.0.0"
                    }
                }
            })
            return True
        except Exception as e:
            print(f"MCP启动失败: {e}")
            return False

    def _send_request(self, request):
        """发送请求到MCP服务器"""
        if not self.process:
            raise RuntimeError("MCP服务器未启动")

        json_str = json.dumps(request)
        message = f"Content-Length: {len(json_str)}\r\n\r\n{json_str}"

        self.process.stdin.write(message)
        self.process.stdin.flush()

    def _read_response(self):
        """读取MCP服务器响应"""
        if not self.process:
            raise RuntimeError("MCP服务器未启动")

        # 读取响应头
        headers = {}
        while True:
            line = self.process.stdout.readline()
            if not line:
                break
            line = line.strip()
            if not line:
                break
            if ":" in line:
                key, value = line.split(":", 1)
                headers[key.strip()] = value.strip()

        # 读取响应体
        content_length = int(headers.get("Content-Length", 0))
        if content_length > 0:
            body = self.process.stdout.read(content_length)
            return json.loads(body)

        return None

    def call_tool(self, tool_name, params=None):
        """
        调用MCP工具

        Args:
            tool_name: 工具名称 (如 "mcp__web_reader__webReader")
            params: 工具参数

        Returns:
            工具执行结果
        """
        if params is None:
            params = {}

        request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": params
            }
        }

        self._send_request(request)
        response = self._read_response()

        if response and "result" in response:
            return response["result"]
        elif response and "error" in response:
            raise RuntimeError(f"MCP错误: {response['error']}")
        else:
            return None

    def web_reader(self, url, return_format="markdown", retain_images=True):
        """
        读取网页内容

        Args:
            url: 要读取的网页URL
            return_format: 返回格式 (markdown 或 text)
            retain_images: 是否保留图片

        Returns:
            网页内容 (markdown格式)
        """
        return self.call_tool("mcp__web_reader__webReader", {
            "url": url,
            "return_format": return_format,
            "retain_images": retain_images
        })

    def stop(self):
        """停止MCP服务器"""
        if self.process:
            self.process.terminate()
            self.process = None


# 全局MCP客户端实例
_mcp_client = None


def get_mcp_client():
    """获取全局MCP客户端实例"""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient()
        _mcp_client.start()
    return _mcp_client


def fetch_page_content(url):
    """
    便捷函数：获取网页内容

    Args:
        url: 网页URL

    Returns:
        网页markdown内容
    """
    client = get_mcp_client()
    result = client.web_reader(url)

    if result and "content" in result:
        return result["content"]
    return None


if __name__ == "__main__":
    # 测试MCP客户端
    print("测试MCP客户端...")

    client = MCPClient()
    if client.start():
        print("MCP服务器启动成功!")

        # 测试读取网页
        test_url = "https://example.com"
        print(f"\n读取网页: {test_url}")
        content = client.web_reader(test_url)

        if content:
            print(f"成功获取内容，长度: {len(str(content))} 字符")
            print(f"内容预览: {str(content)[:200]}...")
        else:
            print("获取内容失败")

        client.stop()
    else:
        print("MCP服务器启动失败")
