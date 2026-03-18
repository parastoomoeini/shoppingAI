"""
Test script for AI Shopping Assistant
Run this to verify your setup and see example outputs
"""
import os
import sys

# Default configuration for StepFun API
DEFAULT_BASE_URL = "https://api.stepfun.com/v1"
DEFAULT_MODEL = "step-3.5-flash"
DEFAULT_API_KEY = "3Ypfd7ckn18f7m0t58dR5P6YlfA2Du4NQ3hF7ntiLpFTfb8ZD4pBanMH3Zy3rzOrG"

def check_environment():
    """Check if environment variables are set"""
    print("=== Checking Environment Variables ===")

    api_key = os.environ.get("STEP_API_KEY") or os.environ.get("OPENAI_API_KEY") or DEFAULT_API_KEY
    base_url = os.environ.get("OPENAI_BASE_URL") or DEFAULT_BASE_URL
    model = os.environ.get("OPENAI_MODEL") or DEFAULT_MODEL

    if api_key:
        print(f"✓ API Key: {'*' * 20}{api_key[-4:]}")
    else:
        print("✗ API Key: Not set!")
        print("\nPlease set your API key:")
        print("  Windows (CMD): set STEP_API_KEY=your_key_here")
        print("  Windows (PS): $env:STEP_API_KEY='your_key_here'")
        print("  Linux/Mac: export STEP_API_KEY='your_key_here'")
        return False

    print(f"✓ Base URL: {base_url}")
    print(f"✓ Model: {model}")
    return True


def run_test_queries():
    """Run example test queries"""
    from shopping_agent import run_shopping_agent

    print("\n=== Running Test Queries ===\n")

    test_queries = [
        "Find wireless headphones under $200",
        "Compare prices of iPhone 15",
        "Which is better: AirPods Pro or Sony WF-1000XM5?",
        "What do reviews say about iPhone 15?",
        "Recommend running shoes for long distance"
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}: {query}")
        print('='*60)
        try:
            result = run_shopping_agent(query, use_tools=True)
            print(result)
        except Exception as e:
            print(f"Error: {e}")
        print()


if __name__ == "__main__":
    if check_environment():
        print("\nEnvironment check passed! Running test queries...\n")

        response = input("Do you want to run test queries? This will use API tokens. (y/n): ")
        if response.lower() == 'y':
            run_test_queries()
        else:
            print("\nSkipped tests. You can run the agent manually:")
            print('  python shopping_agent.py "Find wireless headphones under $200"')
    else:
        print("\nPlease set up your environment variables first.")
        sys.exit(1)
