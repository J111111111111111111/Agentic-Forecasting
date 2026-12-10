"""Legacy Agent 1 CLI launcher; use python -m src.agent1.cli for new commands."""
from .agent1.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
