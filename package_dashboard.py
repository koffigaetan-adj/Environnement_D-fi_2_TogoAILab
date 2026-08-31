"""Crée Defi2_Togo_dashboard.zip : tout le nécessaire pour exécuter le dashboard.

Lancement :  python package_dashboard.py
"""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Defi2_Togo_dashboard.zip"

INCLUDE_DIRS = ["dashboard", "src", "data/processed", ".streamlit", "tests"]
INCLUDE_FILES = ["requirements.txt", "README.md", "Dockerfile",
                 "data/togo_boundary.geojson",
                 "reports/Rapport_Defi2_Togo.pdf", "reports/Rapport_Defi2_Togo.pptx",
                 "reports/rapport_powerpoint.txt"]
SKIP = {"__pycache__", ".ipynb_checkpoints", ".pytest_cache"}


def _iter_files():
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for f in base.rglob("*"):
            if f.is_file() and not any(part in SKIP for part in f.parts):
                yield f
    for name in INCLUDE_FILES:
        f = ROOT / name
        if f.exists():
            yield f


def build():
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in _iter_files():
            z.write(f, f.relative_to(ROOT))
            n += 1
    print(f"écrit : {OUT.name}  ({n} fichiers, {OUT.stat().st_size / 1024:.0f} Ko)")


if __name__ == "__main__":
    build()
