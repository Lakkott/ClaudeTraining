"""
Entrypoint kept for backwards compatibility.
Code has been split into:
  src/agent.py     — tools, schemas, and agentic loop
  src/dashboard.py — CLI interface
"""
from dashboard import main

if __name__ == "__main__":
    main()
