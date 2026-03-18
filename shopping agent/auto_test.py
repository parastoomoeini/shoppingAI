"""
自动化的Agent测试和答案验证脚本（无需用户交互）
"""
import os
import sys
from shopping_agent import run_shopping_agent


def test_agent_with_query(query):
    """测试Agent并验证答案"""
    print("=" * 60)
    print(f"测试查询: {query}")
    print("=" * 60)
    
    try:
        result = run_shopping_agent(query, use_tools=True)
        
        if isinstance(result, dict):
            answer = result.get('answer', '')
            tools = result.get('tools', [])
            
            print(f"\n✓ Agent响应成功")
            print(f"\n使用的工具 ({len(tools)} 次):")
            for i, tool in enumerate(tools, 1):
                print(f"  {i}. {tool['tool']}")
                if tool.get('args'):
                    print(f"     参数: {tool['args']}")
            
            print(f"\nAgent答案:")
            print("-" * 60)
            print(answer[:500] + "..." if len(answer) > 500 else answer)
            print("-" * 60)
            
            # 验证答案
            print(f"\n答案验证:")
            verify_answer(query, answer, tools)
            
            return True
        elif isinstance(result, str):
            print(f"⚠️  Agent返回字符串: {result[:200]}")
            return False
        else:
            print(f"✗ Agent返回格式异常: {type(result)}")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_answer(query, answer, tools):
    """验证答案的质量"""
    checks = []
    
    # 检查1: 是否使用了工具
    if tools:
        checks.append(("✓", "使用了工具进行查询"))
    else:
        checks.append(("⚠", "没有使用工具，可能依赖模型知识"))
    
    # 检查2: 答案长度
    if len(answer) > 150:
        checks.append(("✓", f"答案详细 ({len(answer)} 字符)"))
    elif len(answer) > 50:
        checks.append(("⚠", f"答案较短 ({len(answer)} 字符)"))
    else:
        checks.append(("✗", f"答案过短 ({len(answer)} 字符)"))
    
    # 检查3: 是否包含具体产品
    product_keywords = ['sony', 'bose', 'apple', 'samsung', 'nike', 'dell', 'hp', 'lenovo', 'jbl', 'anker']
    if any(kw in answer.lower() for kw in product_keywords):
        checks.append(("✓", "包含具体产品品牌"))
    else:
        checks.append(("⚠", "可能缺少具体产品信息"))
    
    # 检查4: 是否包含价格
    if '$' in answer or 'price' in answer.lower() or '￥' in answer or '¥' in answer:
        checks.append(("✓", "包含价格信息"))
    else:
        checks.append(("⚠", "可能缺少价格信息"))
    
    # 检查5: 是否包含评分
    if 'rating' in answer.lower() or 'star' in answer.lower() or '分' in answer:
        checks.append(("✓", "包含评分信息"))
    else:
        checks.append(("⚠", "可能缺少评分信息"))
    
    # 检查6: 格式化
    if any(marker in answer for marker in ['**', '##', '-', '•', '1.', '2.', '3.']):
        checks.append(("✓", "使用了格式化"))
    else:
        checks.append(("⚠", "格式可以更清晰"))
    
    # 显示检查结果
    for status, message in checks:
        print(f"  {status} {message}")
    
    # 计算通过率
    passed = sum(1 for status, _ in checks if status == "✓")
    total = len(checks)
    percentage = (passed / total) * 100
    
    print(f"\n通过率: {passed}/{total} ({percentage:.1f}%)")
    
    if percentage >= 70:
        print("✅ 答案质量良好")
    elif percentage >= 50:
        print("⚠️  答案质量一般")
    else:
        print("❌ 答案质量需要改进")
    
    return percentage


def check_api_config():
    """检查API配置"""
    print("=" * 60)
    print("检查API配置")
    print("=" * 60)
    
    api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL") or "https://api.stepfun.com/v1"
    
    if api_key:
        print(f"✓ API Key: {'*' * 20}{api_key[-4:]}")
    else:
        print("✓ 使用默认API Key (内置)")
    
    print(f"✓ Base URL: {base_url}")
    print()


def main():
    print("\n" + "=" * 60)
    print("Shopping Agent 自动化测试和答案验证")
    print("=" * 60 + "\n")
    
    # 检查配置
    check_api_config()
    
    # 运行测试查询
    test_queries = [
        "Find wireless headphones under $200",
        "What are the best running shoes under $150?",
        "Recommend a laptop for students under $800",
        "Find skincare products for dry skin"
    ]
    
    results = []
    for i, query in enumerate(test_queries, 1):
        print(f"\n\n")
        success = test_agent_with_query(query)
        results.append(success)
    
    # 总结
    print("\n\n")
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"成功: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 所有测试通过！Agent运行正常。")
    elif passed > 0:
        print(f"\n⚠️  {total - passed} 个测试失败")
    else:
        print("\n❌ 所有测试失败，请检查配置。")
    
    print("\n如何判断Agent答案是否正确：")
    print("1. ✓ 检查是否使用了正确的工具")
    print("2. ✓ 检查答案是否包含具体的产品信息（品牌、型号）")
    print("3. ✓ 检查答案是否包含价格信息")
    print("4. ✓ 检查答案是否包含评分或推荐理由")
    print("5. ✓ 检查答案格式是否清晰易读")
    print("6. ✓ 检查答案长度是否合理（不要太短）")
    
    print("\n如何确认MCP是否在运行：")
    print("1. 查看Agent是否调用了工具函数")
    print("2. 检查工具调用是否返回了正确的数据")
    print("3. 查看答案是否基于工具返回的数据生成")
    print("4. 如果使用了MCP工具（如Tavily搜索），检查是否有网络请求")


if __name__ == "__main__":
    main()
