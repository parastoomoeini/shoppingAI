# AI Shopping Assistant Agent

An intelligent shopping assistant that helps users find, compare, and choose the best products online based on their needs, budget, and preferences.

## Features

- **Interactive Chat**: Multi-turn conversation with memory of your preferences
- **Product Search**: Find products by category with budget filtering
- **Price Comparison**: Compare prices across different platforms/stores
- **Product Comparison**: Compare features between two products
- **Review Analysis**: Summarize customer reviews and assess trustworthiness
- **Personalized Recommendations**: Get recommendations based on specific needs
- **Product Details**: Get detailed specifications for products

## Quick Start

### 🌟 Interactive Chat Mode (推荐)

双击运行 `chat.bat` 开始多轮对话：

```
chat.bat
```

**聊天命令：**
- 直接输入你的问题开始对话
- 输入 `quit`、`exit` 或 `q` 退出
- 输入 `clear` 或 `reset` 清空对话历史

**示例对话：**
```
🛍️  You: Find wireless headphones under $200
🤖 Assistant: [展示选项...]

🛍️  You: Tell me more about the Audio-Technica ones
🤖 Assistant: [详细介绍...]

🛍️  You: Compare them with Sony headphones
🤖 Assistant: [对比分析...]

🛍️  You: quit
```

### 📝 Single Query Mode

运行 `run.bat` 进行单次查询：

```bash
run.bat "Find wireless headphones under $200"
```

### 🎯 Example Queries Menu

双击运行 `run_examples.bat` 选择预设查询：

```
run_examples.bat
```

## Installation

1. Python 依赖已安装 ✅
2. StepFun API 已配置 ✅

## Example Queries

```bash
# Product search with budget
"Find wireless headphones under $200"

# Price comparison
"Compare prices of iPhone 15"

# Product comparison
"Which is better: AirPods Pro or Sony WF-1000XM5?"

# Review analysis
"What do reviews say about Sony WH-1000XM5?"

# Personalized recommendation
"I need running shoes for long distance running"

# Follow-up questions in chat mode
"Tell me more about the first option"
"Is there anything cheaper?"
"Compare it with Brooks Ghost"
```

## Supported Product Categories

| Category | Available Products |
|----------|-------------------|
| Wireless Headphones | Sony WH-1000XM5, Bose QC45, JBL, Anker, Audio-Technica |
| Laptops | MacBook Air, Dell XPS, ASUS Zenbook, HP Pavilion, Lenovo |
| Smartphones | iPhone 15, Samsung Galaxy S24, Google Pixel 8, OnePlus 12 |
| Running Shoes | Brooks Ghost, Hoka Clifton, Nike Pegasus, ASICS, Saucony |
| Skincare | CeraVe, The Ordinary, La Roche-Posay, Neutrogena |
| Cameras | Sony A7 IV, Canon EOS R6 II, Nikon Z6 III, Fujifilm X-S20 |

## Project Structure

```
shopping agent/
├── chat.py               # 交互式聊天程序 (新增!)
├── chat.bat              # 启动聊天界面
├── shopping_agent.py     # 单次查询程序
├── run.bat               # 单次查询启动器
├── run_examples.bat      # 示例查询菜单
├── test_agent.py         # 测试脚本
├── example_queries.md    # 示例查询文档
├── requirements.txt      # Python 依赖
└── README.md            # 本文件
```

## How It Works

1. **User Input**: 用户通过聊天界面或命令行输入问题
2. **Context Memory**: 记住对话历史，支持多轮对话
3. **Tool Selection**: LLM 选择合适的工具获取数据
4. **Data Retrieval**: 从模拟数据库获取产品信息
5. **Response Generation**: LLM 综合数据生成友好回复

### Available Tools

| Tool | Purpose |
|------|---------|
| `search_products` | 按类别、预算、特性搜索产品 |
| `compare_prices` | 比较不同平台的价格 |
| `compare_products` | 对比两个产品的特性 |
| `analyze_reviews` | 分析和总结用户评论 |
| `get_recommendations` | 获取个性化推荐 |
| `get_product_details` | 获取详细产品规格 |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `STEP_API_KEY` | StepFun API key | Pre-configured |
| `OPENAI_BASE_URL` | API base URL | `https://api.stepfun.com/v1` |
| `OPENAI_MODEL` | Model to use | `step-3.5-flash` |

## Tips for Better Results

1. **Be specific**: 提供具体的产品类别和预算
2. **Multi-turn conversations**: 在聊天模式下连续提问以获得更好的推荐
3. **Compare options**: 让助手对比不同产品以做出最佳选择
4. **Check reviews**: 在购买前查看评论分析

## Future Enhancements

- Real web scraping for live pricing and reviews
- Integration with e-commerce APIs (Amazon, eBay, etc.)
- User preferences storage across sessions
- Multi-language support (Chinese/English)
- Image-based product search
- Price alerts and tracking

## Vercel Deployment

This project can be deployed to Vercel for serverless hosting.

### Deployment Steps

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/your-username/ai-shopping-assistant.git
   git push -u origin main
   ```

2. **Deploy to Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your GitHub repository
   - Vercel will automatically detect the `vercel.json` configuration
   - Click "Deploy"

3. **Environment Variables**
   In Vercel project settings, add these environment variables:
   - `STEP_API_KEY` or `OPENAI_API_KEY`: Your API key
   - `OPENAI_BASE_URL`: `https://api.stepfun.com/v1` (default)
   - `OPENAI_MODEL`: `step-3.5-flash` (default)

4. **Access Your App**
   After deployment, Vercel will provide a URL like:
   `https://your-project-name.vercel.app`

### Project Structure for Vercel

```
shopping agent/
├── api/
│   └── index.py              # Vercel serverless function
├── index.html                # Frontend (moved from templates/)
├── vercel.json              # Vercel configuration
├── shopping_agent.py        # Core logic
├── requirements.txt         # Python dependencies
└── README.md              # This file
```

### API Endpoints

- `GET /` - Returns API information
- `POST /api/chat` - Chat with the shopping assistant
- `POST /api/clear-session` - Clear conversation history

## License

MIT License
