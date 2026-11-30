"""Vercel serverless entry point: serves the FastAPI backend under /api on the same domain as the frontend."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
# Neon: use the direct connection (asyncpg prepared statements don't mix with the PgBouncer pooler).
if os.environ.get("DATABASE_URL_UNPOOLED"):
    os.environ["DATABASE_URL"] = os.environ["DATABASE_URL_UNPOOLED"]
os.environ.setdefault("MARKET_DATA_FILE", str(ROOT / "frontend-web" / "public" / "data" / "replay.json"))

from app.main import app  # noqa: E402,F401
