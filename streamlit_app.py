"""Root entrypoint for cloud deployment (Streamlit Community Cloud, Render, etc.)."""

from pathlib import Path
import runpy
import sys

ROOT_DIR = Path(__file__).resolve().parent
DASH_DIR = ROOT_DIR / "F_Dashboard"
for p in (str(ROOT_DIR), str(DASH_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

runpy.run_path(str(ROOT_DIR / "Unified_App" / "unified_app.py"), run_name="__main__")
