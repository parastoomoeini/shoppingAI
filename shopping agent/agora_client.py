"""
Agora Product Search Client
Direct client for searching products on Agora (SearchAgora)
"""
import json
import sys
from agora.client import Agora
from openai import OpenAI

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class AgoraClient:
    """Simple client for Agora product search"""

    def __init__(self):
        self.client = Agora()

    def search_products(self, query: str, count: int = 10, page: int = 1,
                       price_min: int = 0, price_max: int = 100000,
                       sort: str = "relevance", order: str = "desc"):
        """Search for products on Agora"""
        try:
            response = self.client.search_products(
                query=query,
                count=count,
                page=page,
                price_min=price_min,
                price_max=price_max,
                sort=sort,
                order=order
            )
            if hasattr(response, 'status_code'):
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": f"HTTP {response.status_code}", "detail": response.text}
            return response
        except Exception as e:
            return {"error": str(e)}

    def get_product_detail(self, slug: str):
        """Get details for a specific product"""
        try:
            response = self.client.get_product_detail(slug=slug)
            if hasattr(response, 'status_code'):
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": f"HTTP {response.status_code}", "detail": response.text}
            return response
        except Exception as e:
            return {"error": str(e)}

    def format_product(self, product):
        """Format a product for display"""
        name = product.get('name', 'Unknown')
        price = product.get('price', 'N/A')
        store = product.get('store', 'Unknown')
        slug = product.get('slug', '')
        image = product.get('image', '')
        url = product.get('url', '')

        result = f"\n{'='*60}\n"
        result += f"📦 {name}\n"
        result += f"{'='*60}\n"
        result += f"💰 Price: ${price}\n"
        result += f"🏪 Store: {store}\n"
        result += f"🔗 URL: {url}\n"
        if image:
            result += f"🖼️  Image: {image}\n"
        result += f"🆔 Slug: {slug}\n"
        result += f"{'='*60}\n"
        return result


def run_search(query: str, count: int = 5):
    """Run a product search and display results"""
    client = AgoraClient()

    print(f"\n🔍 Searching Agora for: '{query}'")
    print(f"📊 Results: {count} items\n")

    result = client.search_products(query, count=count)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        if "detail" in result:
            print(f"   Details: {result['detail']}")
        return

    products = result.get('data', {}).get('Products', [])

    if not products:
        print("❌ No products found.")
        return

    print(f"✅ Found {len(products)} products:\n")

    for i, product in enumerate(products, 1):
        print(f"\n[{i}] {client.format_product(product)}")

    # Show hasMore
    has_more = result.get('data', {}).get('hasMore', False)
    if has_more:
        print(f"\n⚠️  More results available. Use page parameter to fetch next page.")


def run_with_ai(query: str, api_key: str, base_url: str = "https://api.stepfun.com/v1",
                model: str = "step-3.5-flash"):
    """Run product search with AI assistance"""
    client = AgoraClient()
    llm = OpenAI(api_key=api_key, base_url=base_url)

    # First, search for products
    print(f"\n🔍 Searching Agora for: '{query}'")
    result = client.search_products(query, count=10)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return

    products = result.get('data', {}).get('Products', [])

    if not products:
        print("❌ No products found.")
        return

    print(f"✅ Found {len(products)} products. Asking AI to analyze...\n")

    # Format products for AI
    products_text = json.dumps(products[:5], indent=2, ensure_ascii=False)

    messages = [
        {
            "role": "system",
            "content": "You are a helpful shopping assistant. Analyze the product search results and provide recommendations in Chinese. Highlight the best options based on price, quality, and relevance."
        },
        {
            "role": "user",
            "content": f"用户搜索: {query}\n\n搜索结果:\n{products_text}\n\n请分析这些产品并给出推荐。"
        }
    ]

    resp = llm.chat.completions.create(
        model=model,
        messages=messages
    )

    print(resp.choices[0].message.content)


if __name__ == "__main__":
    import os

    # Get configuration from environment
    api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL") or os.environ.get("DEFAULT_BASE_URL") or "https://api.stepfun.com/v1"
    model = os.environ.get("OPENAI_MODEL") or os.environ.get("DEFAULT_MODEL") or "step-3.5-flash"

    # Get query from command line or use default
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "wireless headphones"

    if api_key:
        run_with_ai(query, api_key, base_url, model)
    else:
        run_search(query)
