"""
交互式购物助手 - 多轮对话
"""
import os
import sys
import json

# Fix encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from openai import OpenAI

# Default configuration for StepFun API
DEFAULT_BASE_URL: str = "https://api.stepfun.com/v1"
DEFAULT_MODEL: str = "step-3.5-flash"
DEFAULT_API_KEY: str = "3Ypfd7ckn18f7m0t58dR5P6YlfA2Du4NQ3hF7ntiLpFTfb8ZD4pBanMH3Zy3rzOrG"

client = OpenAI(
    api_key=os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY") or DEFAULT_API_KEY,
    base_url=os.environ.get("OPENAI_BASE_URL") or DEFAULT_BASE_URL
)

# ==================== MOCK DATA ====================
def search_products(category, budget=None, features=None):
    """Search for products based on category, budget, and features"""
    products = {
        "wireless headphones": [
            {"name": "Sony WH-1000XM5", "price": 348, "rating": 4.8, "features": ["Noise cancelling", "30hr battery", "Multipoint"], "platform": "Amazon"},
            {"name": "Bose QuietComfort 45", "price": 279, "rating": 4.6, "features": ["Noise cancelling", "24hr battery", "Comfortable"], "platform": "Best Buy"},
            {"name": "JBL Tune 760NC", "price": 99, "rating": 4.3, "features": ["Noise cancelling", "35hr battery", "Foldable"], "platform": "Amazon"},
            {"name": "Anker Soundcore Life Q30", "price": 79, "rating": 4.5, "features": ["Noise cancelling", "40hr battery", "Lightweight"], "platform": "Amazon"},
            {"name": "Audio-Technica ATH-M50xBT2", "price": 199, "rating": 4.7, "features": ["Studio quality", "50hr battery", "Wireless"], "platform": "Amazon"}
        ],
        "laptop": [
            {"name": "MacBook Air M3", "price": 1099, "rating": 4.9, "features": ["M3 chip", "18hr battery", "2.7lbs"], "platform": "Apple"},
            {"name": "Dell XPS 13", "price": 849, "rating": 4.5, "features": ["Intel i5", "12hr battery", "2.6lbs"], "platform": "Dell"},
            {"name": "ASUS Zenbook 14", "price": 699, "rating": 4.4, "features": ["AMD Ryzen 7", "14hr battery", "OLED display"], "platform": "Amazon"},
            {"name": "HP Pavilion Aero", "price": 799, "rating": 4.3, "features": ["Ryzen 5", "11hr battery", "2.2lbs"], "platform": "HP"},
            {"name": "Lenovo IdeaPad Slim 7", "price": 649, "rating": 4.2, "features": ["Intel i7", "10hr battery", "16GB RAM"], "platform": "Amazon"}
        ],
        "skincare": [
            {"name": "CeraVe Moisturizing Cream", "price": 16, "rating": 4.7, "features": ["Hydrating", "Fragrance-free", "Non-comedogenic"], "platform": "Amazon"},
            {"name": "The Ordinary Niacinamide", "price": 8, "rating": 4.6, "features": ["Pore minimizing", "Oil control", "10% formula"], "platform": "Sephora"},
            {"name": "La Roche-Posay Cicaplast", "price": 22, "rating": 4.8, "features": ["Soothing", "Repairing", "Sensitive skin"], "platform": "Sephora"},
            {"name": "Neutrogena Hydro Boost", "price": 18, "rating": 4.5, "features": ["Hydrating", "Oil-free", "Hyaluronic acid"], "platform": "Amazon"},
            {"name": "First Aid Beauty Ultra Repair", "price": 32, "rating": 4.7, "features": ["Intense relief", "Colloidal oatmeal", "Fragrance-free"], "platform": "Sephora"}
        ],
        "running shoes": [
            {"name": "Brooks Ghost 15", "price": 140, "rating": 4.8, "features": ["Neutral", "Cushioned", "12oz weight"], "platform": "Brooks"},
            {"name": "Hoka Clifton 9", "price": 145, "rating": 4.7, "features": ["Max cushion", "Lightweight", "9.5oz weight"], "platform": "Hoka"},
            {"name": "Nike Pegasus 40", "price": 130, "rating": 4.6, "features": ["Versatile", "Responsive", "9.2oz weight"], "platform": "Nike"},
            {"name": "ASICS Gel-Kayano 30", "price": 160, "rating": 4.7, "features": ["Stability", "Support", "10.8oz weight"], "platform": "ASICS"},
            {"name": "Saucony Endorphin Speed 3", "price": 170, "rating": 4.9, "features": ["Speed", "Plate technology", "8.3oz weight"], "platform": "Saucony"}
        ],
        "smartphone": [
            {"name": "iPhone 15", "price": 799, "rating": 4.7, "features": ["A16 chip", "48MP camera", "USB-C"], "platform": "Apple"},
            {"name": "Samsung Galaxy S24", "price": 799, "rating": 4.6, "features": ["Snapdragon 8", "50MP camera", "AI features"], "platform": "Samsung"},
            {"name": "Google Pixel 8", "price": 699, "rating": 4.8, "features": ["Tensor G3", "Best camera", "7yr updates"], "platform": "Google"},
            {"name": "OnePlus 12", "price": 799, "rating": 4.5, "features": ["Snapdragon 8", "100W charging", "Hasselblad camera"], "platform": "Amazon"}
        ],
        "camera": [
            {"name": "Sony A7 IV", "price": 2498, "rating": 4.9, "features": ["33MP full-frame", "4K60p", "5-axis IBIS"], "platform": "B&H"},
            {"name": "Canon EOS R6 II", "price": 2299, "rating": 4.8, "features": ["24MP full-frame", "4K60p", "Dual card slots"], "platform": "B&H"},
            {"name": "Nikon Z6 III", "price": 1999, "rating": 4.7, "features": ["24.5MP", "6K N-Log", "Weather sealed"], "platform": "B&H"},
            {"name": "Fujifilm X-S20", "price": 1299, "rating": 4.6, "features": ["26MP APS-C", "IBIS", "Film sims"], "platform": "Amazon"}
        ]
    }

    category_lower = category.lower()
    results = []
    for cat, prods in products.items():
        if category_lower in cat.lower() or cat.lower() in category_lower:
            results.extend(prods)

    if budget:
        results = [p for p in results if p["price"] <= budget]

    if not results:
        results = [{"name": "No products found", "price": 0, "rating": 0, "features": [], "platform": "N/A"}]

    return json.dumps({"category": category, "budget": budget, "products": results})


def compare_prices(product_name):
    """Compare prices of a product across different platforms"""
    prices = {
        "iphone 15": {
            "Apple": "$799",
            "Amazon": "$799",
            "Best Buy": "$799",
            "Walmart": "$789",
            "B&H Photo": "$799"
        },
        "macbook air": {
            "Apple": "$1099",
            "Amazon": "$1049",
            "Best Buy": "$999",
            "B&H Photo": "$1049"
        },
        "sony wh-1000xm5": {
            "Amazon": "$348",
            "Best Buy": "$348",
            "Walmart": "$328",
            "Target": "$348"
        },
        "samsung galaxy s24": {
            "Samsung": "$799",
            "Amazon": "$799",
            "Best Buy": "$749",
            "Walmart": "$779"
        },
        "brooks ghost": {
            "Brooks": "$140",
            "Amazon": "$140",
            "Road Runner Sports": "$140",
            "Dick's Sporting Goods": "$130"
        },
        "hoka clifton": {
            "Hoka": "$145",
            "Amazon": "$145",
            "Running Warehouse": "$140",
            "Zappos": "$145"
        }
    }

    product_lower = product_name.lower()
    for key, value in prices.items():
        if key in product_lower or product_lower in key:
            return json.dumps({"product": product_name, "prices": value})

    return json.dumps({"product": product_name, "prices": {"No data found": "N/A"}})


def compare_products(product1, product2):
    """Compare features between two products"""
    comparisons = {
        ("airpods pro", "sony wf-1000xm5"): {
            "Product 1": "AirPods Pro 2",
            "Product 2": "Sony WF-1000XM5",
            "Price": "$249 vs $299",
            "Battery": "6hr + 24hr case vs 8hr + 24hr case",
            "ANC": "Excellent vs Superior",
            "Sound Quality": "Balanced vs Detailed bass",
            "Comfort": "Universal fit vs Multiple tips",
            "Verdict": "Choose AirPods for Apple ecosystem, Sony for audio quality"
        },
        ("canon", "sony"): {
            "Product 1": "Canon EOS R6 II",
            "Product 2": "Sony A7 IV",
            "Price": "$2299 vs $2498",
            "Sensor": "24MP vs 33MP",
            "AF System": "Excellent vs Superior (759 points)",
            "Video": "4K60p vs 4K60p",
            "Lens Selection": "Growing vs Extensive",
            "Verdict": "Canon for color science, Sony for AF and lens options"
        },
        ("brooks ghost", "hoka clifton"): {
            "Product 1": "Brooks Ghost 15",
            "Product 2": "Hoka Clifton 9",
            "Price": "$140 vs $145",
            "Weight": "12oz vs 9.5oz",
            "Cushion": "Balanced vs Maximum",
            "Best For": "Daily training vs Long distance",
            "Durability": "High vs High",
            "Verdict": "Brooks for versatility, Hoka for maximum cushion"
        }
    }

    key = (product1.lower(), product2.lower())
    for k, v in comparisons.items():
        if product1.lower() in k[0] and product2.lower() in k[1]:
            return json.dumps({"comparison": v})

    return json.dumps({
        "product1": product1,
        "product2": product2,
        "comparison": "Detailed comparison not available in database. Try being more specific with product names."
    })


def analyze_reviews(product_name):
    """Analyze and summarize reviews for a product"""
    reviews = {
        "iphone 15": {
            "total_reviews": 15420,
            "average_rating": 4.7,
            "summary": "Users praise the USB-C finally arriving, excellent camera performance, and improved battery life. Some mention the design is too similar to iPhone 14.",
            "pros": ["USB-C charging", "Excellent camera system", "Great battery life", "Powerful A16 chip", "Durable design"],
            "cons": ["Minimal design changes", "60Hz display", "Expensive", "No telephoto on base model"],
            "trustworthy": "85% of reviews are verified purchases"
        },
        "sony wh-1000xm5": {
            "total_reviews": 8732,
            "average_rating": 4.8,
            "summary": "Highly rated for industry-leading noise cancellation and improved comfort. Users note the lighter design and better sound quality over previous generation.",
            "pros": ["Best-in-class ANC", "Comfortable fit", "Excellent sound", "Great battery", "Multipoint connection"],
            "cons": ["Doesn't fold", "Expensive", "No power off button", "Carrying case not premium"],
            "trustworthy": "92% of reviews are verified purchases"
        },
        "hoka clifton": {
            "total_reviews": 12450,
            "average_rating": 4.7,
            "summary": "Runners love the maximum cushioning with surprisingly low weight. Great for long-distance running and recovery. Break-in period is minimal.",
            "pros": ["Maximum cushion", "Lightweight", "Smooth ride", "Durable outsole", "Wide toe box"],
            "cons": ["Narrow for some", "Expensive", "Less ground feel", "Shallow lacing"],
            "trustworthy": "89% of reviews are verified purchases"
        },
        "brooks ghost": {
            "total_reviews": 18200,
            "average_rating": 4.8,
            "summary": "The Ghost 15 is praised as the most balanced daily trainer. Great cushion-to-weight ratio with smooth ride. Perfect for neutral runners.",
            "pros": ["Balanced cushion", "Smooth ride", "Durable", "Versatile", "True to size"],
            "cons": ["Not for stability needs", "Less cushion than Hoka", "Regular updates"],
            "trustworthy": "94% of reviews are verified purchases"
        },
        "macbook air": {
            "total_reviews": 25000,
            "average_rating": 4.9,
            "summary": "Users love the M3 chip performance, incredible 18-hour battery life, and lightweight design. Perfect for students and professionals.",
            "pros": ["Amazing battery", "Fast M3 chip", "Lightweight", "Quiet operation", "Great screen"],
            "cons": ["Only 2 USB-C ports", "Base 8GB RAM", "No fan", "Expensive upgrades"],
            "trustworthy": "91% of reviews are verified purchases"
        }
    }

    product_lower = product_name.lower()
    for key, value in reviews.items():
        if key in product_lower or product_lower in key:
            return json.dumps({"product": product_name, "review_analysis": value})

    return json.dumps({"product": product_name, "review_analysis": "Review data not available for this product."})


def get_recommendations(category, preferences, budget=None):
    """Get personalized product recommendations"""
    recommendations = {
        "long distance running": {
            "top_pick": {
                "name": "Saucony Endorphin Speed 3",
                "reason": "Best balance of cushion and speed for long distances",
                "price": 170,
                "rating": 4.9
            },
            "alternative": "Brooks Ghost 15 (for neutral runners) or Hoka Clifton 9 (for max cushion)",
            "tip": "Consider going half size up for long-distance comfort"
        },
        "lightweight laptop travel": {
            "top_pick": {
                "name": "MacBook Air M3",
                "reason": "Best combination of weight (2.7lbs), battery (18hrs), and performance",
                "price": 1099,
                "rating": 4.9
            },
            "alternative": "ASUS Zenbook 14 (OLED display, lighter on budget) or HP Pavilion Aero (2.2lbs)",
            "tip": "Consider 13-14 inch screen for portability"
        },
        "student laptop": {
            "top_pick": {
                "name": "ASUS Zenbook 14",
                "reason": "Great value with performance, portability and OLED display perfect for studies",
                "price": 699,
                "rating": 4.4
            },
            "alternative": "Dell XPS 13 (premium build) or Lenovo IdeaPad Slim 7 (more RAM)",
            "tip": "Prioritize battery life and portability for campus use"
        },
        "dry skin skincare": {
            "top_pick": {
                "name": "CeraVe Moisturizing Cream",
                "reason": "Fragrance-free, contains ceramides and hyaluronic acid for deep hydration",
                "price": 16,
                "rating": 4.7
            },
            "alternative": "La Roche-Posay Cicaplast (for very dry/sensitive) or First Aid Beauty Ultra Repair",
            "tip": "Apply on damp skin for better absorption"
        }
    }

    pref_lower = preferences.lower()
    for key, value in recommendations.items():
        if pref_lower in key or key in pref_lower:
            return json.dumps({"category": category, "preferences": preferences, "recommendation": value})

    return json.dumps({"category": category, "preferences": preferences, "recommendation": "Please be more specific about your needs (e.g., 'long distance running', 'lightweight travel', etc.)"})


def get_product_details(product_name):
    """Get detailed information about a specific product"""
    details = {
        "iphone 15": {
            "name": "iPhone 15",
            "price": "$799",
            "specifications": {
                "Display": "6.1-inch Super Retina XDR OLED",
                "Chip": "A16 Bionic",
                "Camera": "48MP Main + 12MP Ultra Wide",
                "Battery": "Up to 20 hours video playback",
                "Storage": "128GB, 256GB, 512GB",
                "Ports": "USB-C",
                "Water Resistance": "IP68"
            },
            "best_for": "Apple ecosystem users, content creators",
            "release_date": "September 2023"
        },
        "macbook air m3": {
            "name": "MacBook Air 13-inch M3",
            "price": "$1099",
            "specifications": {
                "Display": "13.6-inch Liquid Retina",
                "Chip": "Apple M3 (8-core CPU, 10-core GPU)",
                "Memory": "8GB or 16GB unified",
                "Storage": "256GB, 512GB, 1TB, 2TB",
                "Battery": "Up to 18 hours",
                "Weight": "2.7 pounds",
                "Ports": "2x Thunderbolt/USB 4, MagSafe, headphone jack"
            },
            "best_for": "Students, professionals needing portability",
            "release_date": "March 2024"
        },
        "sony wh-1000xm5": {
            "name": "Sony WH-1000XM5",
            "price": "$348",
            "specifications": {
                "Driver": "30mm dynamic drivers",
                "Battery": "Up to 30 hours (ANC on)",
                "Charging": "3 min charge = 3 hours playback",
                "Weight": "250g",
                "Noise Cancellation": "Industry-leading ANC",
                "Codecs": "LDAC, AAC, SBC",
                "Multipoint": "Yes, up to 2 devices"
            },
            "best_for": "Commuters, office workers, audiophiles",
            "release_date": "May 2023"
        }
    }

    product_lower = product_name.lower()
    for key, value in details.items():
        if key in product_lower or product_lower in key:
            return json.dumps({"product": product_name, "details": value})

    return json.dumps({"product": product_name, "details": "Product details not available. Please try the exact product name."})


# ==================== TOOL DEFINITIONS ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Search for products based on category, optional budget limit, and optional features",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Product category (e.g., 'wireless headphones', 'laptop', 'skincare', 'running shoes', 'smartphone', 'camera')"},
                    "budget": {"type": "number", "description": "Maximum budget in dollars"},
                    "features": {"type": "string", "description": "Specific features to look for"}
                },
                "required": ["category"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_prices",
            "description": "Compare prices of a specific product across different platforms/stores",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Name of the product to compare prices for"}
                },
                "required": ["product_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_products",
            "description": "Compare features between two products",
            "parameters": {
                "type": "object",
                "properties": {
                    "product1": {"type": "string", "description": "First product name"},
                    "product2": {"type": "string", "description": "Second product name"}
                },
                "required": ["product1", "product2"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_reviews",
            "description": "Analyze and summarize reviews for a specific product",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Name of the product to analyze reviews for"}
                },
                "required": ["product_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_recommendations",
            "description": "Get personalized product recommendations based on user needs and preferences",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Product category"},
                    "preferences": {"type": "string", "description": "User's specific needs or use case (e.g., 'long distance running', 'lightweight for travel', 'dry skin')"},
                    "budget": {"type": "number", "description": "Maximum budget in dollars"}
                },
                "required": ["category", "preferences"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_product_details",
            "description": "Get detailed specifications and information about a specific product",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Exact name of the product"}
                },
                "required": ["product_name"]
            }
        }
    }
]

# Function mapping
functions = {
    "search_products": search_products,
    "compare_prices": compare_prices,
    "compare_products": compare_products,
    "analyze_reviews": analyze_reviews,
    "get_recommendations": get_recommendations,
    "get_product_details": get_product_details
}


def run_shopping_chat():
    """Interactive shopping chat with conversation history"""

    # System prompt
    system_content = """You are an AI Shopping Assistant Agent. Your goal is to help users find, compare, and choose the best products online.

IMPORTANT RULES:
1. Must use tools to query real product data, do NOT make up information
2. Remember conversation context - if user asks follow-up questions, relate to previous responses
3. For product searches, use search_products with the category and budget if specified
4. For price comparisons, use compare_prices to get prices across platforms
5. For comparing two products, use compare_products
6. For review analysis, use analyze_reviews to summarize customer feedback
7. For personalized recommendations, use get_recommendations with the user's specific needs
8. For detailed product specs, use get_product_details
9. When user mentions budget, ALWAYS include it in the search
10. Present results in a clear, organized manner with markdown formatting when helpful
11. Include prices, ratings, and key features in your recommendations
12. Be conversational and friendly - remember what the user asked before

Always be helpful, honest about limitations, and focus on finding the best value for the user's needs."""

    # Conversation history
    messages = [
        {"role": "system", "content": system_content}
    ]

    # Welcome message
    print("\n" + "="*60)
    print("🛒 AI Shopping Assistant - Interactive Chat")
    print("="*60)
    print("\nHello! I'm your personal shopping assistant.")
    print("I can help you:")
    print("  • Find products within your budget")
    print("  • Compare prices across stores")
    print("  • Compare different products")
    print("  • Analyze customer reviews")
    print("  • Get personalized recommendations")
    print("\nType 'quit', 'exit', or 'q' to end the conversation.")
    print("Type 'clear' or 'reset' to start a new conversation.")
    print("-"*60 + "\n")

    while True:
        try:
            # Get user input
            user_input = input("🛍️  You: ").strip()

            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'q', 'bye']:
                print("\n👋 Thanks for shopping with me! Have a great day!\n")
                break

            # Check for clear commands
            if user_input.lower() in ['clear', 'reset']:
                messages = [{"role": "system", "content": system_content}]
                print("\n✨ Conversation cleared. How can I help you?\n")
                continue

            # Skip empty input
            if not user_input:
                continue

            # Add user message to history
            messages.append({"role": "user", "content": user_input})

            # Process with LLM (multi-round tool calling)
            for _ in range(5):
                response = client.chat.completions.create(
                    model=os.environ.get("OPENAI_MODEL") or DEFAULT_MODEL,
                    messages=messages,
                    tools=tools
                )

                message = response.choices[0].message
                messages.append(message)

                # If no tool calls, we have the final answer
                if not message.tool_calls:
                    break

                # Execute tool calls
                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    func_args = json.loads(tool_call.function.arguments)

                    result = functions[func_name](**func_args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

            # Display assistant's response
            if message.content:
                print(f"\n🤖 Assistant: {message.content}\n")
            else:
                print("\n🤖 Assistant: (No response)\n")

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Have a great day!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            continue


if __name__ == "__main__":
    run_shopping_chat()
