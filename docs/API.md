# Agri by tech-AI — REST API Documentation

Base URL: `http://127.0.0.1:8000`

All endpoints except `/api/health`, `/api/auth/register`, and `/api/auth/login` require `Authorization: Bearer <jwt_token>`.

## Authentication
- `POST /api/auth/register` — Register a farmer account and return JWT token.
- `POST /api/auth/login` — Authenticate with email/password and return JWT token.
- `GET /api/auth/me` — Retrieve authenticated user and farmer profile.
- `PUT /api/auth/profile` — Update user details, district, primary crops, and `preferred_language` (`en` | `kn`).

## Farm Management
- `GET /api/dashboard/summary` — Aggregated counts and financial summary for the authenticated farmer.
- `GET /api/farms`, `POST /api/farms`, `DELETE /api/farms/{farm_id}` — Farm CRUD (ownership enforced).
- `GET /api/fields`, `POST /api/fields`, `DELETE /api/fields/{field_id}` — Field CRUD.
- `GET /api/activities`, `POST /api/activities`, `PATCH /api/activities/{activity_id}`, `DELETE /api/activities/{activity_id}` — Farm activity scheduling.

## Expenses & Profit
- `GET /api/expenses`, `POST /api/expenses`, `DELETE /api/expenses/{expense_id}`
- `GET /api/harvests`, `POST /api/harvests`, `DELETE /api/harvests/{harvest_id}`
- `GET /api/profit/summary` — Total expenses, gross revenue, net profit/loss, profit per acre, and category breakdown.

## AI & Advisory
- `GET /api/models/status` — Readiness status of ONNX and scikit-learn models.
- `POST /api/analyze` — Multipart leaf image upload (`file`, optional `field_id`). Runs `plantvillage_efficientnet.onnx` if present, or returns honest `unavailable` status.
- `GET /api/disease-scans/{scan_id}/report` — Downloadable PDF diagnosis report.
- `GET /api/disease-library` — Curated bilingual (EN/KN) PlantVillage disease guidance.
- `POST /api/recommend-crop` — Runs `crop_model.pkl` if present, or transparent rule-based agronomic reference fallback.
- `POST /api/soil/analyze` — Indian Soil Health Card NPK/pH/EC/OC classification.
- `POST /api/irrigation/calculate` — FAO-56 Kc irrigation volume & schedule advisor.
- `POST /api/yield/estimate` — Baseline agronomic yield range estimator.
- `POST /api/pest-weed/analyze` — Pest/weed architecture endpoint (reports `unavailable` until models are provided).
- `POST /api/assistant/chat`, `GET /api/assistant/history` — Bilingual EN/KN assistant (configured LLM or curated KB).
- `GET /api/history` — Combined scan, crop, soil, and irrigation history.

## Weather & Mandi Prices
- `GET /api/weather/search?q=<city>` — Open-Meteo geocoding search.
- `GET /api/weather?location=<name>` — Open-Meteo current + 7-day forecast + alerts + SQLite cache fallback.
- `GET /api/market-prices?state=Karnataka&district=&commodity=` — Live Government of India `data.gov.in` AGMARKNET mandi prices (requires `DATA_GOV_API_KEY` in `.env`).
