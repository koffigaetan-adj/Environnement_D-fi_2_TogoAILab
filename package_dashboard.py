"""Crée Defi2_Togo_dashboard.zip : tout le nécessaire pour exécuter le dashboard.

Lancement :  python package_dashboard.py
"""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Defi2_Togo_dashboard.zip"

INCLUDE_DIRS = ["dashboard", "src", "data/processed", ".streamlit", "tests"]
# (source, nom dans l'archive) — permet de renommer à la volée
INCLUDE_FILES = [
    ("dashboard/requirements.txt", "requirements.txt"),   # jeu minimal, orienté dashboard
    ("dashboard/README.md", "README.md"),                 # README orienté dashboard
    ("Dockerfile", "Dockerfile"),
    ("data/togo_boundary.geojson", "data/togo_boundary.geojson"),
    ("reports/Rapport_Analyse_Defi2_TogoAILab.gaetan.adjai.pdf",
     "reports/Rapport_Analyse_Defi2_TogoAILab.gaetan.adjai.pdf"),
]
# fichiers promus à la racine de l'archive : à ne pas dupliquer depuis leur dossier
_PROMOTED = {"dashboard/requirements.txt", "dashboard/README.md"}
SKIP = {"__pycache__", ".ipynb_checkpoints", ".pytest_cache"}


def _iter_files():
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for f in base.rglob("*"):
            rel = f.relative_to(ROOT).as_posix()
            if f.is_file() and rel not in _PROMOTED and not any(part in SKIP for part in f.parts):
                yield f, str(f.relative_to(ROOT))
    for src_name, arcname in INCLUDE_FILES:
        f = ROOT / src_name
        if f.exists():
            yield f, arcname


def build():
    n = 0
    seen = set()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f, arcname in _iter_files():
            if arcname in seen:
                continue
            seen.add(arcname)
            z.write(f, arcname)
            n += 1
    print(f"écrit : {OUT.name}  ({n} fichiers, {OUT.stat().st_size / 1024:.0f} Ko)")


if __name__ == "__main__":
    build()
