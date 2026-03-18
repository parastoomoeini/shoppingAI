## AI Shopping Assistant - Example Queries

### Basic Queries (Single Tool)

```bash
# T1 - Search products with budget
python shopping_agent.py "Find the best wireless headphones under $200"

# T2 - General product search
python shopping_agent.py "What is a good laptop for students?"

# T3 - Product category search
python shopping_agent.py "Show me running shoes for long distance running"

# T4 - Skincare recommendation
python shopping_agent.py "Recommend a skincare product for dry skin"
```

### Price Comparison

```bash
# T5 - Compare prices across platforms
python shopping_agent.py "Compare the price of iPhone 15 on different websites"

# T6 - Budget check
python shopping_agent.py "Is MacBook Air cheaper on Amazon than Apple?"

# T7 - Multiple product price check
python shopping_agent.py "What are the prices for Sony WH-1000XM5 across stores?"
```

### Product Comparison

```bash
# T8 - Headphone comparison
python shopping_agent.py "Which is better: AirPods Pro or Sony WF-1000XM5?"

# T9 - Camera comparison
python shopping_agent.py "Compare Canon and Sony mirrorless cameras"

# T10 - Laptop comparison
python shopping_agent.py "Compare MacBook Air vs Dell XPS 13"
```

### Review Analysis

```bash
# T11 - Review summary
python shopping_agent.py "What do people say about iPhone 15?"

# T12 - Detailed review analysis
python shopping_agent.py "Summarize the reviews of Sony WH-1000XM5 headphones"

# T13 - Review trustworthiness
python shopping_agent.py "Are the reviews for Hoka Clifton shoes trustworthy?"
```

### Personalized Recommendations

```bash
# T14 - Running shoes recommendation
python shopping_agent.py "I need running shoes for long distance running"

# T15 - Travel laptop recommendation
python shopping_agent.py "Find a lightweight laptop for travel"

# T16 - Budget-conscious recommendation
python shopping_agent.py "Best smartphone under $800 for photography"
```

### Combined Queries (Multiple Tools)

```bash
# C1 - Complete product research
python shopping_agent.py "I want wireless headphones under $200. Show me options and compare prices across stores"

# C2 - Product deep dive
python shopping_agent.py "Tell me everything about iPhone 15: specs, reviews, and where to buy it cheapest"

# C3 - Comparison with reviews
python shopping_agent.py "Compare AirPods Pro vs Sony WF-1000XM5 and tell me what users say about each"

# C4 - Budget-friendly shopping
python shopping_agent.py "Find the best laptop for students under $700 and analyze reviews"
```

## 🔥 Multi-Round Call Scenarios (Triggers Many Tool Calls)

```bash
# Complete shopping research (6-10 calls expected)
python shopping_agent.py "Help me find the best wireless headphones under $200. Search for products, compare prices across platforms, analyze reviews, and give me your top recommendation"

# Comparative analysis (5-8 calls expected)
python shopping_agent.py "I'm deciding between AirPods Pro and Sony WF-1000XM5. Compare their features, check prices, analyze reviews for both, and tell me which offers better value"

# Running shoe research (6-9 calls expected)
python shopping_agent.py "I need running shoes for marathon training. Find options, compare features, analyze reviews for durability and comfort, and recommend the best pair"

# Camera buying guide (5-8 calls expected)
python shopping_agent.py "I want to buy a mirrorless camera under $2500. Compare Sony and Canon options, check prices, read reviews, and tell me which is better for video"

# Complete laptop research (8-12 calls expected)
python shopping_agent.py "I'm a student needing a laptop. Search for options under $800, compare specs, analyze reviews, check prices across stores, and recommend the best value with reasoning"

# Skincare routine help (4-7 calls expected)
python shopping_agent.py "I have dry sensitive skin. Recommend products, check prices, analyze reviews for effectiveness, and suggest a complete routine"

# Budget optimization (7-10 calls expected) + Markdown table output
python shopping_agent.py "I have $150 for headphones. Find all options, compare features, analyze reviews, and create a comparison table showing price, rating, and key features"

# Gift shopping (6-9 calls expected)
python shopping_agent.py "I want to buy wireless headphones as a gift under $200. Find highly-rated options, analyze what reviewers like, and tell me which would make the best gift"
```

## Advanced Usage Examples

```bash
# Without tools (direct LLM response)
python shopping_agent.py --no-tools "What should I look for when buying running shoes?"

# Complex decision support
python shopping_agent.py "I need a camera for travel photography. Budget $2000. Compare Sony vs Canon, check what reviewers say about portability and image quality, and recommend based on your analysis"

# Value-for-money analysis
python shopping_agent.py "Compare all smartphones around $700. Analyze which offers the best value for money based on specs, ratings, and reviews"
```

## Supported Product Categories

| Category | Example Products |
|----------|-----------------|
| Wireless Headphones | Sony WH-1000XM5, Bose QC45, AirPods Pro |
| Laptops | MacBook Air, Dell XPS, ASUS Zenbook |
| Smartphones | iPhone 15, Samsung Galaxy S24, Google Pixel |
| Running Shoes | Brooks Ghost, Hoka Clifton, Nike Pegasus |
| Skincare | CeraVe, La Roche-Posay, The Ordinary |
| Cameras | Sony A7, Canon EOS R, Nikon Z series |
