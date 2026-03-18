"""
验证MCP和Agent运行状态的测试脚本
"""
import os
import sys
import subprocess
import json


def test_mcp_connection():
    """测试MCP连接是否正常"""
    print("=== 测试MCP连接 ===\n")
    
    # 检查是否有TAVILY_API_KEY
    tavily_key = os.environ.get("TAVILY_API_KEY")
    if not tavily_key:
        print("✗ TAVILY_API_KEY 环境变量未设置")
        print("  请设置: export TAVILY_API_KEY='your_key_here'")
        return False
    
    print(f"✓ TAVILY_API_KEY 已设置: {'*' * 20}{tavily_key[-4:]}")
    
    # 检查npx是否可用
    try:
        result = subprocess.run(["npx", "--version"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✓ npx 可用: {result.stdout.strip()}")
        else:
            print("✗ npx 不可用")
            return False
    except Exception as e:
        print(f"✗ npx 检查失败: {e}")
        return False
    
    # 尝试启动MCP进程
    print("\n尝试启动MCP进程...")
    try:
        env = os.environ.copy()
        proc = subprocess.Popen(
            ["npx", "-y", "tavily-mcp@0.1.4"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            shell=True,
            encoding='utf-8',
            errors='replace',
        )
        
        # 发送初始化请求
        init_msg = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test-client", "version": "1.0.0"}
            }
        }) + "\n"
        
        proc.stdin.write(init_msg)
        proc.stdin.flush()
        
        # 读取响应
        line = proc.stdout.readline()
        if line:
            try:
                response = json.loads(line)
                if "result" in response:
                    print("✓ MCP进程启动成功")
                    print(f"  服务器信息: {response['result'].get('serverInfo', {})}")
                    proc.terminate()
                    return True
            except json.JSONDecodeError:
                pass
        
        proc.terminate()
        print("✗ MCP进程启动失败")
        return False
        
    except Exception as e:
        print(f"✗ MCP测试失败: {e}")
        return False


def test_shopping_agent():
    """测试Shopping Agent"""
    print("\n=== 测试Shopping Agent ===\n")
    
    try:
        from shopping_agent import run_shopping_agent
        
        # 检查API配置
        api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("✗ API Key 未设置")
            return False
        
        print(f"✓ API Key 已设置")
        
        # 运行简单测试
        print("\n运行测试查询...")
        test_query = "Find wireless headphones under $200"
        print(f"查询: {test_query}")
        
        result = run_shopping_agent(test_query, use_tools=True)
        
        if isinstance(result, dict):
            answer = result.get('answer', '')
            tools = result.get('tools', [])
            print(f"\n✓ Agent响应成功")
            print(f"  答案长度: {len(answer)} 字符")
            print(f"  工具调用次数: {len(tools)}")
            
            if tools:
                print(f"\n  使用的工具:")
                for i, tool in enumerate(tools, 1):
                    print(f"    {i}. {tool['tool']} {tool['args']}")
            
            print(f"\n  答案预览:")
            print(f"  {answer[:200]}...")
            
            return True
        else:
            print(f"✗ Agent返回格式异常: {type(result)}")
            return False
            
    except Exception as e:
        print(f"✗ Shopping Agent测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_answer_correctness(query, answer, tools_used):
    """验证答案的正确性"""
    print("\n=== 验证答案正确性 ===\n")
    
    checks = []
    
    # 检查1: 是否使用了工具
    if tools_used:
        checks.append(("✓", "Agent使用了工具进行查询"))
    else:
        checks.append(("✗", "Agent没有使用任何工具"))
    
    # 检查2: 答案长度是否合理
    if len(answer) > 100:
        checks.append(("✓", f"答案长度合理 ({len(answer)} 字符)"))
    else:
        checks.append(("⚠", f"答案可能过短 ({len(answer)} 字符)"))
    
    # 检查3: 答案是否包含价格信息（如果是产品查询）
    if any(keyword in query.lower() for keyword in ['price', 'under', 'budget', '$']):
        if '$' in answer or 'price' in answer.lower():
            checks.append(("✓", "答案包含价格信息"))
        else:
            checks.append(("⚠", "答案可能缺少价格信息"))
    
    # 检查4: 答案是否包含产品名称
    if any(keyword in query.lower() for keyword in ['headphones', 'laptop', 'phone', 'shoes']):
        if any(keyword in answer.lower() for keyword in ['sony', 'bose', 'apple', 'nike', 'samsung']):
            checks.append(("✓", "答案包含具体产品品牌"))
        else:
            checks.append(("⚠", "答案可能缺少具体产品信息"))
    
    # 检查5: 答案是否结构化
    if any(marker in answer for marker in ['**', '##', '-', '•', '1.', '2.']):
        checks.append(("✓", "答案使用了格式化"))
    else:
        checks.append(("⚠", "答案格式可能不够清晰"))
    
    # 显示检查结果
    for status, message in checks:
        print(f"{status} {message}")
    
    # 计算通过率
    passed = sum(1 for status, _ in checks if status == "✓")
    total = len(checks)
    print(f"\n通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    return passed / total >= 0.6


def main():
    print("=" * 60)
    print("Shopping Agent MCP和答案验证测试")
    print("=" * 60)
    
    # 测试MCP
    mcp_ok = test_mcp_connection()
    
    # 测试Shopping Agent
    agent_ok = test_shopping_agent()
    
    # 如果Agent测试成功，验证答案
    if agent_ok:
        try:
            from shopping_agent import run_shopping_agent
            
            test_query = "Find wireless headphones under $200"
            result = run_shopping_agent(test_query, use_tools=True)
            
            if isinstance(result, dict):
                answer = result.get('answer', '')
                tools = result.get('tools', [])
                
                print(f"\n{'='*60}")
                print(f"测试查询: {test_query}")
                print('='*60)
                
                verify_answer_correctness(test_query, answer, tools)
                
        except Exception as e:
            print(f"答案验证失败: {e}")
    
    # 总结
    print(f"\n{'='*60}")
    print("测试总结")
    print('='*60)
    print(f"MCP连接: {'✓ 通过' if mcp_ok else '✗ 失败'}")
    print(f"Shopping Agent: {'✓ 通过' if agent_ok else '✗ 失败'}")
    
    if mcp_ok and agent_ok:
        print("\n🎉 所有测试通过！你的系统运行正常。")
    else:
        print("\n⚠️  部分测试失败，请检查配置。")


if __name__ == "__main__":
    main()
