"""Stable shared repository entry; business logic lives in the content-agent app."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from projects.rsi_content_agent.apps.memory_cli import main

if __name__ == '__main__':
    raise SystemExit(main())
