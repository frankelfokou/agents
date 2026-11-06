#!/usr/bin/env python3
"""wiki-crosslinker — punto di ingresso della riga di comando.

La logica vive nel pacchetto `wikicross/`; questo file serve solo a rendere il
comando eseguibile con `python3 scripts/crosslink.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from wikicross.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
