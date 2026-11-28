"""Configuration de l'application, lue dans les variables d'environnement."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Chemin de la base SQLite
DB_PATH = Path(os.environ.get("LUTECIA_DB_PATH", ROOT / "data" / "lutecia.db"))

# Dossier du front servi par FastAPI. Chaîne vide : l'API est servie seule.
_frontend = os.environ.get("LUTECIA_FRONTEND_DIR", str(ROOT / "frontend"))
FRONTEND_DIR = Path(_frontend) if _frontend else None

# Origines autorisées à appeler l'API depuis un navigateur (séparées par des virgules, « * » pour toutes)
CORS_ORIGINS = [o.strip() for o in os.environ.get("LUTECIA_CORS_ORIGINS", "").split(",") if o.strip()]

VAT_RATE = 0.20
