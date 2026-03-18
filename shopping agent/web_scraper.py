"""
真实网页抓取模块
使用真正的网络请求获取实时数据，不使用假数据！
"""
import sys
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
import re
import time
from urllib.parse import urljoin, urlparse, quote
import urllib3


class RealWebScraper:
    """真实的网页抓取器"""

    def __init__(self):
        self.session = requests.Session()
        # 禁用SSL警告
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        # 设置真实的浏览器headers以避免被阻止
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive'
        })

    def fetch_page(self, url, timeout=20, retries=2):
        """
        获取网页内容并转换为markdown

        Args:
            url: 网页URL
            timeout: 超时时间（秒）
            retries: 重试次数

        Returns:
            markdown格式的网页内容
        """
        last_error = None

        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=timeout, verify=False, allow_redirects=True)
                response.raise_for_status()

                # 检测编码
                response.encoding = response.apparent_encoding or 'utf-8'

                # 解析HTML
                soup = BeautifulSoup(response.text, 'lxml')

                # 移除不需要的元素
                for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe', 'noscript']):
                    element.decompose()

                # 转换为markdown
                markdown_content = md(str(soup), heading_style="ATX")

                # 清理多余空白
                markdown_content = re.sub(r'\n\s*\n', '\n\n', markdown_content)
                markdown_content = markdown_content.strip()

                return {
                    "success": True,
                    "url": url,
                    "content": markdown_content[:10000],  # 限制长度
                    "title": soup.title.string.strip() if soup.title else "无标题",
                    "status_code": response.status_code
                }

            except requests.RequestException as e:
                last_error = str(e)
                if attempt < retries - 1:
                    time.sleep(0.5)
                    continue
                return {
                    "success": False,
                    "url": url,
                    "error": f"网络错误: {last_error}"
                }
            except Exception as e:
                return {
                    "success": False,
                    "url": url,
                    "error": f"解析错误: {str(e)}"
                }

    def search_products(self, query, budget=None):
        """
        使用多个搜索引擎搜索产品（支持中国网络环境）

        Args:
            query: 搜索查询
            budget: 可选预算

        Returns:
            搜索结果
        """
        search_query = query
        if budget:
            search_query += f" under ${budget}"

        # 尝试多个搜索引擎
        search_engines = [
            ("百度", f"https://www.baidu.com/s?wd={quote(search_query)}"),
            ("必应", f"https://cn.bing.com/search?q={quote(search_query)}"),
        ]

        all_results = []

        for engine_name, search_url in search_engines:
            result = self.fetch_page(search_url)

            if result["success"]:
                try:
                    soup = BeautifulSoup(result["content"], 'lxml')
                    engine_results = []

                    # 通用搜索结果解析
                    for item in soup.find_all(['div', 'li'], class_=lambda x: x and any(c in str(x) for c in ['result', 'c-container', 'b_algo']))[:8]:
                        try:
                            # 尝试多种选择器
                            title_elem = (item.find(['h3', 'h2', 'a']) or
                                         item.find(class_=lambda x: x and ('title' in str(x).lower())))

                            if title_elem:
                                title = title_elem.get_text(strip=True)
                                # 清理标题
                                title = re.sub(r'\s+', ' ', title)
                                if len(title) > 80:
                                    title = title[:80] + "..."

                                link = ""
                                if title_elem.name == 'a':
                                    link = title_elem.get('href', '')
                                else:
                                    link_elem = item.find('a')
                                    if link_elem:
                                        link = link_elem.get('href', '')

                                # 获取描述
                                snippet_elem = item.find(['p', 'span', 'div'],
                                                        class_=lambda x: x and ('desc' in str(x).lower() or
                                                                             'abstract' in str(x).lower() or
                                                                             'content' in str(x).lower()))
                                snippet = snippet_elem.get_text(strip=True)[:150] if snippet_elem else ""

                                engine_results.append({
                                    "title": title,
                                    "link": link,
                                    "snippet": snippet,
                                    "engine": engine_name
                                })
                        except:
                            continue

                    all_results.extend(engine_results)

                    if engine_results:
                        break  # 如果找到结果就停止尝试其他引擎

                except Exception as e:
                    continue

        return {
            "success": len(all_results) > 0,
            "search_results": all_results[:10],
            "query": search_query
        }

    def scrape_amazon_product(self, product_name):
        """
        尝试从Amazon获取产品信息

        Args:
            product_name: 产品名称

        Returns:
            产品信息
        """
        search_url = f"https://www.amazon.com/s?k={quote(product_name)}"

        try:
            response = self.session.get(search_url, timeout=20, verify=False, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'lxml')
            products = []

            for item in soup.select('[data-component-type="s-search-result"]')[:5]:
                try:
                    title_elem = item.select_one('h2 a span')
                    price_elem = item.select_one('.a-price .a-offscreen')
                    rating_elem = item.select_one('i.a-icon-star-small')
                    link_elem = item.select_one('h2 a')

                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        price = price_elem.get_text(strip=True) if price_elem else "价格不可用"
                        rating = rating_elem.get_text(strip=True) if rating_elem else "无评分"
                        link = ""

                        if link_elem and link_elem.get('href'):
                            link = urljoin("https://www.amazon.com", link_elem.get('href'))

                        products.append({
                            "title": title,
                            "price": price,
                            "rating": rating,
                            "link": link
                        })
                except:
                    continue

            return {
                "success": True,
                "source": "Amazon",
                "products": products
            }

        except Exception as e:
            return {
                "success": False,
                "source": "Amazon",
                "error": str(e)
            }

    def get_product_reviews(self, product_name):
        """
        获取产品评论摘要

        Args:
            product_name: 产品名称

        Returns:
            评论信息
        """
        review_url = f"https://www.google.com/search?q={quote(product_name + ' reviews')}"

        result = self.fetch_page(review_url)
        result["query"] = product_name
        result["source"] = "Google Reviews Search"

        return result


# 全局实例
_scraper = None


def get_scraper():
    """获取全局scraper实例"""
    global _scraper
    if _scraper is None:
        _scraper = RealWebScraper()
    return _scraper


if __name__ == "__main__":
    # 测试scraper
    print("测试真实网页抓取器...")

    scraper = RealWebScraper()

    # 测试1: 获取简单网页
    print("\n1. 测试获取百度首页 (测试基本连接):")
    result = scraper.fetch_page("https://www.baidu.com")
    if result["success"]:
        print(f"✓ 成功获取: {result['title']}")
        print(f"内容长度: {len(result['content'])} 字符")
    else:
        print(f"✗ 失败: {result['error']}")

    # 测试2: 搜索产品
    print("\n2. 测试产品搜索:")
    result = scraper.search_products("wireless headphones", 200)
    if result["success"]:
        print(f"✓ 搜索成功，找到 {len(result.get('search_results', []))} 个结果")
        for i, r in enumerate(result.get('search_results', [])[:3], 1):
            print(f"  {i}. {r.get('title', '无标题')[:60]}...")
    else:
        print(f"✗ 失败: {result['error']}")

    # 测试3: Amazon搜索
    print("\n3. 测试Amazon搜索:")
    result = scraper.scrape_amazon_product("Sony WH-1000XM5")
    if result["success"]:
        print(f"✓ 找到 {len(result['products'])} 个产品")
        for p in result['products'][:2]:
            print(f"  - {p['title'][:50]}... | {p['price']}")
    else:
        print(f"✗ 失败: {result['error']}")

    print("\n测试完成！")
