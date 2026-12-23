#!/usr/bin/env python3
"""Generic trace ingest CLI wrapper (requires --kind ops|model)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from metax_knowledge.trace import cli_main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(cli_main(None))
