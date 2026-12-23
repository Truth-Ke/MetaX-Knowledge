#!/usr/bin/env python3
"""Local issue triage CLI wrapper (draft only, no posting)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.issue import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
