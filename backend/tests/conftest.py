"""Shared pytest configuration."""

import os
import sys
from pathlib import Path

# Ensure backend/ is on sys.path so `from app.…` imports work from tests/
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
