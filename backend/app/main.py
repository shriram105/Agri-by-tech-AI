
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, settings
from .database import run_migrations
from .ml.crop_model import crop_model
from .ml.disease_model import disease_model
from .routers import (
    ai_router,
    auth_router,
    farm_router,
    finance_router,
    weather_market_router,
)


app = FastAPI(
    title="Agri by tech-AI API",
    version="1.0.0",
    description="AI-Powered Smart Agriculture & Farm Management Platform",
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database initialization
@app.on_event("startup")
def on_startup():
    run_migrations()


# API health check
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "models": {
            "plant_disease_onnx": disease_model.is_available,
            "crop_recommendation_pkl": crop_model.is_available,
        },
    }


# Register API routers
app.include_router(auth_router.router)
app.include_router(farm_router.router)
app.include_router(ai_router.router)
app.include_router(weather_market_router.router)
app.include_router(finance_router.router)


# Frontend configuration
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():

    css_dir = FRONTEND_DIR / "css"
    js_dir = FRONTEND_DIR / "js"

    if css_dir.exists():
        app.mount(
            "/css",
            StaticFiles(directory=str(css_dir)),
            name="css",
        )

    if js_dir.exists():
        app.mount(
            "/js",
            StaticFiles(directory=str(js_dir)),
            name="js",
        )

    # Homepage
    @app.get("/")
    def serve_homepage():
        index_path = FRONTEND_DIR / "index.html"

        if index_path.exists():
            return FileResponse(str(index_path))

        return {"detail": "Frontend index.html not found"}

    # Frontend files and SPA fallback
    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):

        if full_path.startswith("api/"):
            return {"detail": "Not Found"}

        requested_file = (FRONTEND_DIR / full_path).resolve()

        frontend_root = FRONTEND_DIR.resolve()

        if (
            requested_file.is_file()
            and frontend_root in requested_file.parents
        ):
            return FileResponse(str(requested_file))

        return FileResponse(
            str(FRONTEND_DIR / "index.html")
        )
