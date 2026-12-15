"""Entrada do executável da interface: AI Text Provenance Auditor by Jair Lima."""

import multiprocessing

from app.gui import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    raise SystemExit(main())
