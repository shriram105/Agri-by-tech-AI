-- 001_initial_schema.sql
-- Normalized schema for Agri by tech-AI (SQLite & PostgreSQL compatible concepts)

CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    password_hash TEXT NOT NULL,
    preferred_language TEXT NOT NULL DEFAULT 'en',
    role TEXT NOT NULL DEFAULT 'farmer',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

CREATE TABLE IF NOT EXISTS farmer_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    state TEXT DEFAULT 'Karnataka',
    district TEXT DEFAULT 'Davangere',
    taluk_or_village TEXT,
    primary_crops TEXT,
    experience_years INTEGER DEFAULT 0,
    preferred_unit TEXT DEFAULT 'acre',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS farms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    location TEXT NOT NULL,
    state TEXT DEFAULT 'Karnataka',
    district TEXT DEFAULT 'Davangere',
    total_area_acres REAL NOT NULL DEFAULT 0,
    latitude REAL,
    longitude REAL,
    soil_type TEXT DEFAULT 'Red Loam',
    irrigation_source TEXT DEFAULT 'Rainfed',
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_farms_user ON farms(user_id);

CREATE TABLE IF NOT EXISTS fields (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    area_acres REAL NOT NULL,
    soil_type TEXT NOT NULL DEFAULT 'Loamy',
    current_crop TEXT,
    sowing_date TEXT,
    expected_harvest_date TEXT,
    irrigation_method TEXT DEFAULT 'Drip',
    status TEXT DEFAULT 'active',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (farm_id) REFERENCES farms(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_fields_farm ON fields(farm_id);
CREATE INDEX IF NOT EXISTS idx_fields_user ON fields(user_id);

CREATE TABLE IF NOT EXISTS crop_cycles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    field_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    crop_name TEXT NOT NULL,
    season TEXT NOT NULL DEFAULT 'Kharif',
    sowing_date TEXT NOT NULL,
    expected_harvest_date TEXT,
    actual_harvest_date TEXT,
    status TEXT NOT NULL DEFAULT 'growing',
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    field_id INTEGER,
    image_filename TEXT NOT NULL,
    model_status TEXT NOT NULL,
    predicted_class TEXT,
    confidence REAL,
    top_predictions_json TEXT,
    is_healthy INTEGER,
    summary_en TEXT,
    summary_kn TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_disease_scans_user ON disease_scans(user_id);

CREATE TABLE IF NOT EXISTS crop_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    field_id INTEGER,
    nitrogen REAL NOT NULL,
    phosphorus REAL NOT NULL,
    potassium REAL NOT NULL,
    temperature REAL NOT NULL,
    humidity REAL NOT NULL,
    ph REAL NOT NULL,
    rainfall REAL NOT NULL,
    model_used TEXT NOT NULL,
    recommended_crop TEXT NOT NULL,
    top_predictions_json TEXT,
    explanation TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_crop_recs_user ON crop_recommendations(user_id);

CREATE TABLE IF NOT EXISTS soil_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    field_id INTEGER,
    nitrogen REAL NOT NULL,
    phosphorus REAL NOT NULL,
    potassium REAL NOT NULL,
    ph REAL NOT NULL,
    electrical_conductivity REAL,
    organic_carbon REAL,
    soil_moisture REAL,
    measurement_source TEXT NOT NULL DEFAULT 'manual_estimate',
    analysis_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_soil_reports_user ON soil_reports(user_id);

CREATE TABLE IF NOT EXISTS weather_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location_key TEXT NOT NULL UNIQUE,
    location_name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    payload_json TEXT NOT NULL,
    fetched_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_weather_loc ON weather_records(location_key);

CREATE TABLE IF NOT EXISTS market_price_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_key TEXT NOT NULL UNIQUE,
    state TEXT,
    district TEXT,
    market TEXT,
    commodity TEXT,
    payload_json TEXT NOT NULL,
    fetched_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_market_query ON market_price_records(query_key);

CREATE TABLE IF NOT EXISTS irrigation_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    field_id INTEGER,
    crop TEXT NOT NULL,
    field_area_acres REAL NOT NULL,
    soil_type TEXT NOT NULL,
    growth_stage TEXT NOT NULL,
    soil_moisture REAL,
    moisture_source TEXT DEFAULT 'estimated',
    recent_rainfall_mm REAL DEFAULT 0,
    forecast_rainfall_mm REAL DEFAULT 0,
    result_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS farm_activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    farm_id INTEGER,
    field_id INTEGER,
    title TEXT NOT NULL,
    activity_type TEXT NOT NULL DEFAULT 'general',
    scheduled_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    notes TEXT,
    completed_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (farm_id) REFERENCES farms(id) ON DELETE SET NULL,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_activities_user ON farm_activities(user_id);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    farm_id INTEGER,
    field_id INTEGER,
    crop_name TEXT,
    category TEXT NOT NULL,
    amount_inr REAL NOT NULL,
    expense_date TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_expenses_user ON expenses(user_id);

CREATE TABLE IF NOT EXISTS harvest_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    farm_id INTEGER,
    field_id INTEGER,
    crop_name TEXT NOT NULL,
    harvest_date TEXT NOT NULL,
    quantity_quintals REAL NOT NULL,
    selling_price_per_quintal REAL NOT NULL,
    total_revenue_inr REAL NOT NULL,
    buyer_or_market TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_harvests_user ON harvest_records(user_id);

CREATE TABLE IF NOT EXISTS assistant_conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    language TEXT NOT NULL DEFAULT 'en',
    user_message TEXT NOT NULL,
    assistant_reply TEXT NOT NULL,
    source_type TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_assistant_user ON assistant_conversations(user_id);
