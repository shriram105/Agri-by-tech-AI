import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


class Settings:
    APP_NAME: str = "Agri by tech-AI"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_HOST: str = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-insecure-change-me-agri-tech-ai-2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRES_MINUTES: int = int(os.getenv("JWT_EXPIRES_MINUTES", "1440"))

    CORS_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv(
            "CORS_ORIGINS",
            "http://127.0.0.1:8000,http://localhost:8000,http://localhost:5173",
        ).split(",")
        if o.strip()
    ]

    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'agri_platform.db'}")
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))).resolve()
    MAX_UPLOAD_SIZE_BYTES: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10")) * 1024 * 1024

    PLANT_DISEASE_MODEL_PATH: Path = Path(
        os.getenv("PLANT_DISEASE_MODEL_PATH", str(BASE_DIR / "models" / "plantvillage" / "plantvillage_efficientnet.onnx"))
    ).resolve()
    CROP_MODEL_PATH: Path = Path(
        os.getenv("CROP_MODEL_PATH", str(BASE_DIR / "crop_model.pkl"))
    ).resolve()
    PEST_MODEL_PATH: Path = Path(
        os.getenv("PEST_MODEL_PATH", str(BASE_DIR / "models" / "pest_detector.onnx"))
    ).resolve()
    WEED_MODEL_PATH: Path = Path(
        os.getenv("WEED_MODEL_PATH", str(BASE_DIR / "models" / "weed_detector.onnx"))
    ).resolve()

    DATA_GOV_API_KEY: str = os.getenv("DATA_GOV_API_KEY", "").strip()
    DATA_GOV_AGMARKNET_RESOURCE_ID: str = os.getenv(
        "DATA_GOV_AGMARKNET_RESOURCE_ID", "9ef84268-d588-465a-a308-a864a43d0070"
    ).strip()

    OPEN_METEO_FORECAST_URL: str = os.getenv(
        "OPEN_METEO_FORECAST_URL", "https://api.open-meteo.com/v1/forecast"
    )
    OPEN_METEO_GEOCODING_URL: str = os.getenv(
        "OPEN_METEO_GEOCODING_URL", "https://geocoding-api.open-meteo.com/v1/search"
    )

    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "").strip()
    LLM_API_URL: str = os.getenv("LLM_API_URL", "").strip()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
