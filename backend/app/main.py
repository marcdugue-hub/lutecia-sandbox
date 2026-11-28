"""Point d'entrée de l'API LutecIA Consulting.

Lancement : uvicorn backend.app.main:app --reload   (depuis la racine du projet)
Documentation interactive : http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import CORS_ORIGINS, DB_PATH, FRONTEND_DIR
from .routers import admin, dashboard, shop

app = FastAPI(
    title="LutecIA Consulting — API du SI",
    version="1.0.0",
    description=(
        "API REST du système d'information fictif de LutecIA Consulting SARL : catalogue, comptes clients, "
        "commandes, service client et tableau de bord. Base SQLite : `data/lutecia.db`.\n\n"
        "**Bac à sable pédagogique** : aucune authentification, à ne jamais exposer sur internet."
    ),
)

if CORS_ORIGINS:
    app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])

app.include_router(shop.router)
app.include_router(admin.router)
app.include_router(dashboard.router)


@app.get("/api/health", tags=["Divers"], summary="État du service")
def health():
    return {"status": "ok", "database": DB_PATH.name, "database_found": DB_PATH.exists()}


if FRONTEND_DIR and FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
