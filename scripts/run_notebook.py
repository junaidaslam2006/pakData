"""Execute a notebook in place (outputs saved), failing loudly on any cell error.

    python scripts/run_notebook.py kaggle/notebooks/pak_weather/pak_weather.ipynb
"""
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

for p in map(Path, sys.argv[1:]):
    nb = nbformat.read(p, as_version=4)
    t = time.time()
    NotebookClient(nb, timeout=600, kernel_name="pdv", resources={"metadata": {"path": str(p.parent)}}).execute()
    nbformat.write(nb, p)
    print(f"OK {p} ({time.time() - t:.0f}s)")
