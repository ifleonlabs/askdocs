"""Convenience entry point so you can run askdocs without installing.

    python main.py ingest notes.md
    python main.py ask "what does the doc say about X?"
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from askdocs.cli import app  # noqa: E402

if __name__ == "__main__":
    app()
