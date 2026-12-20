# Agri by tech-AI — Smart Agriculture Platform

AI-powered Smart Agriculture and Farm Management Platform designed for Indian farmers, agricultural businesses, students, and researchers, with full **English** and **Kannada (ಕನ್ನಡ)** support.

## Features Implemented
- **Authentication & Security**: Farmer registration, login, PBKDF2-SHA256 password hashing, HS256 JWT tokens, strict per-user data ownership, upload type/size validation, and SQL migrations.
- **Farm & Financial Management**: Farms, fields, activity scheduling, expense tracking, harvest records, and real net profit / profit-per-acre calculations.
- **Plant Disease Intelligence**: ONNX Runtime EfficientNet leaf image inference (`models/plantvillage/plantvillage_efficientnet.onnx`), top-3 predictions, uncertainty warnings, bilingual EN/KN disease library, and downloadable PDF diagnosis reports.
- **Crop Recommendation**: `crop_model.pkl` integration preserving `[N, P, K, temperature, humidity, ph, rainfall]` feature order, with transparent rule-based agronomic reference fallback when the `.pkl` file is absent.
- **Soil Health Intelligence**: Indian Soil Health Card (SHC) NPK, pH, EC, and Organic Carbon classification distinguishing measured laboratory reports from manual estimates.
- **Weather Intelligence**: Open-Meteo geocoding, 7-day forecast, farming spray/heat/rain alerts, and SQLite caching.
- **Indian Mandi Prices**: Government of India `data.gov.in` AGMARKNET integration (Karnataka-prioritized, server-side `DATA_GOV_API_KEY`).
- **Smart Irrigation & Yield**: FAO-56 $K_c$ water requirement calculator and explicit baseline yield range estimator.
- **Farming Assistant**: Configurable external LLM support with curated bilingual EN/KN agricultural knowledge base fallback.

## Project Structure
```
├── .env.example
├── package.json
├── requirements.txt
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth.py
│   │   ├── knowledge_base.py
│   │   ├── ml/
│   │   ├── routers/
│   │   └── services/
│   └── migrations/
│       └── 001_initial_schema.sql
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── app.js
│       ├── api.js
│       ├── charts.js
│       └── i18n.js
├── models/
│   └── README.md
├── docs/
│   └── API.md
└── tests/
    └── test_api.py
```

## Setup & Running Locally
1. Copy `.env.example` to `.env` and set a strong `SECRET_KEY` (and optional `DATA_GOV_API_KEY` / `LLM_API_KEY`).
2. Install Python dependencies (if not already present):
   ```bash
   pip install -r requirements.txt
   ```
3. Start the application (automatically runs SQLite migrations and serves both `/api/*` and the frontend SPA):
   ```bash
   uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
   ```
4. Open `http://127.0.0.1:8000` in your browser.

## Running Tests
```bash
python3 -m unittest discover -s tests -v
npm run check
```

## Known Limitations
- **Missing Pre-trained Model Files**: `models/plantvillage/plantvillage_efficientnet.onnx` and `crop_model.pkl` are not bundled in this environment. Disease inference and pest/weed detection honestly report `unavailable` until real model files are placed in `models/`, and crop recommendation uses an explicitly labeled rule-based agronomic reference fallback.
- **External API Credentials**: Live AGMARKNET mandi prices require `DATA_GOV_API_KEY` from `data.gov.in` in `.env`.
- **Backend/Frontend Stack Adaptation**: Built with FastAPI + zero-build ES6 SPA so the full application runs, builds, and passes integration tests out of the box without external `npm`/`pip` downloads.

## Deployment
- Configure `DATABASE_URL` (PostgreSQL recommended for multi-worker production), `SECRET_KEY`, `CORS_ORIGINS`, and `DATA_GOV_API_KEY` in environment variables.
- Run behind a reverse proxy (Nginx/Caddy) with TLS enabled using multiple Uvicorn/Gunicorn workers:
  `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 4`
