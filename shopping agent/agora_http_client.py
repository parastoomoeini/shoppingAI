"""
Agora HTTP Client
Direct HTTP client for Agora product search using the documented agent routes
"""
import json
import sys
import os
from urllib import request, parse
import http.client
from openai import OpenAI

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class AgoraHTTPClient:
    """Direct HTTP client for Agora product search API"""

    def __init__(self, base_url: str = "https://agora.cstam.com"):
        self.base_url = base_url
        self.headers = {
            "User-Agent": "Agora-Agent/1.0",
            "Accept": "application/json",
        }

    def _make_request(self, endpoint: str, method: str = "GET", params: dict = None, json_data: dict = None):
        """Make an HTTP request to Agora API"""
        url = f"{self.base_url}{endpoint}"

        if params:
            url += f"?{parse.urlencode(params)}"

        if json_data:
            self.headers["Content-Type"] = "application/json"
            data = json.dumps(json_data).encode("utf-8")
        else:
            data = None

        req = request.Request(url, data=data, headers=self.headers, method=method)

        try:
            with request.urlopen(req, timeout=30) as resp:
                result = resp.read().decode("utf-8")
                try:
                    return json.loads(result)
                except:
                    return {"raw": result}
        except Exception as e:
            return {"error": str(e)}

    def get_manifest(self):
        """Get the API manifest"""
        return self._make_request("/api/agent-routes")

    def search_products(self, query: str, count: int = 10, page: int = 1,
                       price_min: int = 0, price_max: int = None,
                       sort: str = "relevance", order: str = "desc"):
        """Search for products on Agora"""
        params = {
            "q": query,
            "count": count,
            "page": page,
        }
        if price_min:
            params["price_min"] = price_min
        if price_max:
            params["price_max"] = price_max
        if sort:
            params["sort"] = sort
        if order:
            params["order"] = order

        return self._make_request("/api/search", params=params)

    def get_product_detail(self, slug: str):
        """Get product details by slug"""
        return self._make_request(f"/api/product/{slug}")


def format_product(product):
    """Format a product for display"""
    name = product.get('name', product.get('title', 'Unknown'))
    price = product.get('price', product.get('current_price', 'N/A'))
    store = product.get('store', product.get('merchant', 'Unknown'))
    slug = product.get('slug', product.get('id', ''))
    image = product.get('image', product.get('image_url', ''))
    url = product.get('url', product.get('product_url', ''))
    brand = product.get('brand', '')

    result = f"\n{'='*60}\n"
    result += f"📦 {name}\n"
    result += f"{'='*60}\n"
    if brand:
        result += f"🏷️  Brand: {brand}\n"
    result += f"💰 Price: ${price}\n"
    result += f"🏪 Store: {store}\n"
    if url:
        result += f"🔗 URL: {url}\n"
    if image:
        result += f"🖼️  Image: {image}\n"
    result += f"🆔 Slug: {slug}\n"
    result += f"{'='*60}\n"
    return result


def run_search(query: str, count: int = 5):
    """Run a product search and display results"""
    client = AgoraHTTPClient()

    print(f"\n🔍 Searching Agora for: '{query}'")
    print(f"📊 Results: {count} items\n")

    # First try to get manifest
    print("📡 Fetching API manifest...")
    manifest = client.get_manifest()
    if "error" not in manifest:
        print("✅ API Manifest received")
    else:
        print(f"⚠️  Could not fetch manifest: {manifest.get('error')}")

    # Search for products
    result = client.search_products(query, count=count)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return

    # Try different response structures
    products = None
    if isinstance(result, dict):
        products = result.get('data', {}).get('Products', [])
        if not products:
            products = result.get('Products', [])
        if not products:
            products = result.get('products', [])
        if not products:
            products = result.get('data', result.get('results', []))

    if isinstance(result, list):
        products = result

    if not products:
        print(f"❌ No products found. Raw response:")
        print(json.dumps(result, indent=2, ensure_ascii=False)[:500])
        return

    print(f"✅ Found {len(products)} products:\n")

    for i, product in enumerate(products, 1):
        print(f"\n[{i}] {format_product(product)}")


def run_with_ai(query: str, api_key: str, base_url: str = "https://api.stepfun.com/v1",
                model: str = "step-3.5-flash"):
    """Run product search with AI assistance"""
    client = AgoraHTTPClient()
    llm = OpenAI(api_key=api_key, base_url=base_url)

    print(f"\n🔍 Searching Agora for: '{query}'")
    result = client.search_products(query, count=10)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return

    # Try different response structures
    products = None
    if isinstance(result, dict):
        products = result.get('data', {}).get('Products', [])
        if not products:
            products = result.get('Products', [])
        if not products:
            products = result.get('products', [])
        if not products:
            products = result.get('data', result.get('results', []))

    if isinstance(result, list):
        products = result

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
