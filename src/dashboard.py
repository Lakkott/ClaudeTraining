"""
CLI dashboard for the sales data Q&A agent.

Run from repo root:
    python src/dashboard.py

Requires:
    pip install -r requirements.txt
    ANTHROPIC_API_KEY set in .env
"""

import os
import sys
import anthropic
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent import run_agent, df, DATA_PATH


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Error: ANTHROPIC_API_KEY environment variable is not set.")

    client = anthropic.Anthropic(api_key=api_key)

    print(f"Sales Data Agent — {len(df)} rows loaded from {os.path.basename(DATA_PATH)}")
    print("Type your question or 'exit' to quit.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            print("Goodbye.")
            break

        print("Agent: ", end="", flush=True)
        answer = run_agent(question, client)
        print(answer)
        print()


if __name__ == "__main__":
    main()
