import os
import sys
from pathlib import Path

# Make `app` importable and force an isolated test environment BEFORE app imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["APP_SECRET_KEY"] = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="  # test-only key
