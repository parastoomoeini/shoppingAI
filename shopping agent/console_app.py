import os
import sys

# Fix encoding for Windows console
if sys.platform == "win32":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from shopping_agent import run_shopping_agent


def print_separator():
    print("=" * 60)


def print_header():
    print_separator()
    print("         AI Shopping Assistant - Console Mode")
    print_separator()
    print("\nI can help you with:")
    print("  - Search products by category and budget")
    print("  - Compare prices across platforms")
    print("  - Compare two products")
    print("  - Analyze product reviews")
    print("  - Get personalized recommendations")
    print("\nType 'quit' or 'exit' to stop\n")
    print_separator()


def main():
    print_header()

    while True:
        try:
            user_input = input("\nYour question: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye! Happy shopping!")
                break

            print("\nSearching...")
            print_separator()

            result = run_shopping_agent(user_input)

            print("\n" + result["answer"])

            if result["tools"]:
                print("\nTools used:")
                for i, tool in enumerate(result["tools"], 1):
                    print(f"  {i}. {tool['tool']} - {tool['args']}")

            print_separator()

        except KeyboardInterrupt:
            print("\n\nGoodbye! Happy shopping!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again.\n")


if __name__ == "__main__":
    main()
