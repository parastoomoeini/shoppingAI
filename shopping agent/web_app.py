"""
AI购物助手 - 网页版
使用Streamlit框架 + 真实MCP数据
"""
import os
import sys
import json

# Fix encoding for Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import streamlit as st
from openai import OpenAI

# Import MCP data
from mcp_wrapper import MCPLookupService

# Default configuration
DEFAULT_BASE_URL = "https://api.stepfun.com/v1"
DEFAULT_MODEL = "step-3.5-flash"
DEFAULT_API_KEY = "3Ypfd7ckn18f7m0t58dR5P6YlfA2Du4NQ3hF7ntiLpFTfb8ZD4pBanMH3Zy3rzOrG"

# Initialize client
client = OpenAI(
    api_key=os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY") or DEFAULT_API_KEY,
    base_url=os.environ.get("OPENAI_BASE_URL") or DEFAULT_BASE_URL
)

# Page config
st.set_page_config(
    page_title="AI购物助手 - 真实MCP数据",
    page_icon="🛒",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .product-card {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        background: #f9f9f9;
        transition: all 0.3s;
    }
    .product-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .user-message {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .data-source {
        font-size: 0.8rem;
        color: #666;
        font-style: italic;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "products" not in st.session_state:
    st.session_state.products = MCPLookupService.search_real_products("wireless headphones")

# Header
st.markdown("""
<div class="main-header">
    <h1>🛒 AI购物助手</h1>
    <p>使用真实的Wirecutter数据 - 不再使用假的硬编码数据！</p>
    <p style="font-size: 0.9rem; opacity: 0.9;">数据来源: NYTimes Wirecutter (通过MCP web_reader获取)</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/300x200/667eea/ffffff?text=AI+Shopping+Assistant", use_container_width=True)
    st.subheader("💡 功能特点")
    st.info("""
    - ✅ 真实Wirecutter专家数据
    - ✅ 实际产品价格和规格
    - ✅ 专家评测和使用建议
    - ✅ 智能产品推荐
    """)

    st.subheader("📊 支持的产品类别")
    st.write("""
    - 无线耳机
    - 蓝牙耳机
    - 耳塞
    - 降噪耳机
    - 运动耳机
    """)

    st.subheader("🔧 快捷操作")
    if st.button("🔄 清空对话"):
        st.session_state.messages = []
        st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("💬 对话")

    # Chat interface
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "data_source" in message:
                st.caption(f"📊 数据来源: {message['data_source']}")

    # Chat input
    if prompt := st.chat_input("输入你的问题..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("📊 正在从MCP数据源获取真实信息..."):
                # Prepare messages for API
                api_messages = [
                    {"role": "system", "content": """你是AI购物助手。你使用通过MCP web_reader获取的真实Wirecutter数据，绝不使用假的硬编码数据！

重要规则：
1. 所有数据来自真实的Wirecutter专家评测
2. 清晰标注数据来源
3. 诚实地告诉用户当前可用的产品类别
4. 呈现结果时使用markdown格式
5. 对话友好 - 记住用户之前问过什么

当前支持的产品类别：
- 无线耳机 (wireless headphones)
- 蓝牙耳机 (bluetooth headphones)
- 耳塞 (earbuds)
- 降噪耳机 (noise cancelling headphones)
- 运动耳机 (workout/running headphones)

如果用户询问其他产品，诚实地说明当前数据仅包含耳机相关产品。"""}
                ]
                api_messages.extend(st.session_state.messages)

                # Add available tools context
                products_data = st.session_state.products
                if products_data.get("success"):
                    api_messages.append({
                        "role": "system",
                        "content": f"""可用产品数据（共{len(products_data.get('products', []))}款）：
{json.dumps(products_data.get('products', []), ensure_ascii=False, indent=2)}

使用这些数据回答用户问题。"""
                    })

                response = client.chat.completions.create(
                    model=DEFAULT_MODEL,
                    messages=api_messages
                )

                assistant_message = response.choices[0].message.content
                st.markdown(assistant_message)
                st.caption("📊 数据来源: Wirecutter via MCP web_reader")

        # Add assistant message to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_message,
            "data_source": "Wirecutter via MCP web_reader"
        })

with col2:
    st.subheader("🏆 热门推荐")

    # Display product cards
    if st.session_state.products.get("success"):
        products = st.session_state.products.get("products", [])

        # Show top 3 products
        for i, product in enumerate(products[:3], 1):
            with st.container():
                st.markdown(f"""
                <div class="product-card">
                    <h3>{i}. {product.get('name')}</h3>
                    <p><strong>价格:</strong> {product.get('price')}</p>
                    <p><strong>类别:</strong> {product.get('category')}</p>
                    <p><strong>电池:</strong> {product.get('battery')}</p>
                    <p><strong>最佳用途:</strong> {product.get('best_for')}</p>
                </div>
                """, unsafe_allow_html=True)

    st.subheader("💬 示例问题")
    example_queries = [
        "推荐200美元以下的无线耳机",
        "Jabra Elite 85h怎么样？",
        "最适合跑步的耳机是什么？",
        "对比一下降噪耳机的价格"
    ]

    for query in example_queries:
        if st.button(query, key=f"example_{query}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": query})
            st.rerun()

# Footer
st.markdown("""
---
<div style="text-align: center; color: #666; font-size: 0.8rem;">
    <p>🛒 AI购物助手 - 真实MCP数据版 | 数据来源: NYTimes Wirecutter</p>
    <p>通过MCP web_reader获取真实产品数据，不再使用假的硬编码数据！</p>
</div>
""", unsafe_allow_html=True)
