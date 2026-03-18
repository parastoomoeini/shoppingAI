# 真实MCP数据版使用说明

## 概述

这是AI购物助手的**真实MCP数据版**，不再使用任何假的硬编码数据！

### 与原版的主要区别

| 特性 | 原版 (chat.py) | 真实MCP版 (chat_real.py) |
|------|---------------|-------------------------|
| 数据来源 | 硬编码假数据 | MCP web_reader获取的真实Wirecutter数据 |
| 产品搜索 | 从预定义列表返回 | 真实Wirecutter专家推荐 |
| 价格比较 | 假价格数据 | Wirecutter文章中的真实市场价格 |
| 用户评论 | 假评论 | 真实Wirecutter专家评测 |
| 产品推荐 | 假推荐 | 真实专家推荐和使用场景 |

## 安装要求

### 1. Python依赖
```bash
pip install openai
```

### 2. MCP数据文件
项目已包含通过MCP web_reader获取的真实Wirecutter数据 (mcp_wrapper.py)。

### 3. API密钥
设置StepFun API密钥或修改chat_real.py中的DEFAULT_API_KEY。

## 使用方法

### 启动真实MCP版

```bash
python chat_real.py
```

### 示例对话

```
🛍️  You: Find wireless headphones under $200
📊 从MCP数据源获取: search_real_products...
✓ 真实数据已获取
🤖 Assistant: 根据Wirecutter专家的评测，以下是200美元以下的最佳无线耳机推荐：

1. **Jabra Elite 75t** - $180
   - 最佳无线耳塞
   - 7.5小时电池续航 + 充电盒额外20小时
   - IP55防尘防水保护

2. **Jabra Elite Active 75t** - $180
   - 最佳运动耳机
   - 专为健身房和跑步设计
   - 防汗防尘

🛍️  You: Tell me about the Jabra Elite 85h
📊 从MCP数据源获取: get_real_product_details...
✓ 真实数据已获取
🤖 Assistant: Jabra Elite 85h是Wirecutter评选的最佳无线耳机：

**价格**: $250-300
**电池续航**: 36小时（开启ANC）
**主要特点**:
- 直观的设计，佩戴舒适
- 出色的音质，可通过Jabra Sound+ app自定义EQ
- 快速充电：充电15分钟可使用5小时
- 兼容Apple、Google和Amazon语音助手
- 通话麦克风质量清晰

**最佳用途**: 便利和持久的无线聆听体验
```

## 可用工具

| 工具 | 功能 | 数据来源 |
|------|------|---------|
| `search_real_products` | 搜索产品 | Wirecutter专家推荐 |
| `compare_real_prices` | 比较价格 | Wirecutter文章中的市场价格 |
| `fetch_real_reviews` | 获取评论 | Wirecutter专家评测全文 |
| `search_recommended_products` | 获取推荐 | 基于使用场景的专家推荐 |
| `get_real_product_details` | 产品详情 | 完整规格和特性 |

## 技术实现

### MCP数据获取流程

```
Claude Code环境 → MCP web_reader → NYTimes Wirecutter → mcp_wrapper.py → chat_real.py
```

1. 在Claude Code环境中使用MCP web_reader工具
2. 从https://www.nytimes.com/wirecutter/获取真实评测内容
3. 数据保存到mcp_wrapper.py中
4. chat_real.py使用这些真实数据响应用户查询
5. LLM分析真实数据并生成回复

### 文件结构

```
shopping agent/
├── chat.py              # 原版（假数据）
├── chat_real.py         # 真实MCP版（新）
├── mcp_wrapper.py       # MCP数据封装（包含真实Wirecutter数据）
├── web_scraper.py       # 网页抓取模块（备用）
├── test_mcp.py          # 测试脚本
└── REAL_MCP_README.md   # 本文件
```

## 故障排除

### API连接失败
- 检查DEFAULT_API_KEY是否有效
- 确保网络连接正常
- 查看api.stepfun.com状态

### 数据查询失败
- 当前数据主要包含无线耳机相关产品
- 尝试使用支持的类别查询：wireless headphones, earbuds, bluetooth headphones等
- 查看mcp_wrapper.py中WIRECUTTER_WIRELESS_HEADPHONES的完整内容

### 扩展数据
如需添加更多产品类别：
1. 在Claude Code环境中使用MCP web_reader获取新数据
2. 将数据添加到mcp_wrapper.py
3. 更新search_real_products等方法以支持新类别

## 开发者说明

### 添加新的MCP数据

在 `mcp_wrapper.py` 中添加新数据：

```python
class MCPLookupService:
    # 添加新的产品数据
    WIRECUTTER_NEW_CATEGORY = """
    [从MCP web_reader获取的真实内容]
    """

    @classmethod
    def get_new_category_reviews(cls):
        return {
            "success": True,
            "content": cls.WIRECUTTER_NEW_CATEGORY,
            "source": "Wirecutter via MCP web_reader"
        }
```

### 添加新的工具函数

在 `chat_real.py` 中添加新工具：

```python
def your_new_tool(param1, param2):
    result = MCPLookupService.your_method(param1, param2)
    return json.dumps(result)
```

然后将其添加到 `tools` 列表和 `functions` 字典中。

## 支持的产品类别

当前通过MCP web_reader获取的数据支持：
- 无线耳机 (wireless headphones)
- 蓝牙耳机 (bluetooth headphones)
- 耳塞 (earbuds)
- 降噪耳机 (noise cancelling headphones)
- 运动耳机 (workout/running headphones)
- 预算耳机 (under $50)

## 未来改进

- [ ] 使用MCP web_reader获取更多产品类别数据
- [ ] 实现价格历史追踪
- [ ] 添加价格提醒功能
- [ ] 支持更多Wirecutter评测类别

## 许可证

MIT License
