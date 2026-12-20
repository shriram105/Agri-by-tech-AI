import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field

from ..auth import get_current_user
from ..config import settings
from ..database import db_session
from ..knowledge_base import DISEASE_GUIDANCE
from ..ml.crop_model import crop_model
from ..ml.disease_model import disease_model
from ..ml.pest_model import detect_pests
from ..services.assistant_service import answer_farming_question
from ..services.irrigation_service import calculate_irrigation
from ..services.pdf_service import generate_disease_report_pdf
from ..services.soil_service import analyze_soil
from ..services.yield_service import estimate_yield

router = APIRouter(prefix="/api", tags=["AI & Advisory"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class CropRecommendRequest(BaseModel):
    nitrogen: float = Field(..., ge=0, le=500)
    phosphorus: float = Field(..., ge=0, le=500)
    potassium: float = Field(..., ge=0, le=500)
    temperature: float = Field(..., ge=-5, le=60)
    humidity: float = Field(..., ge=0, le=100)
    ph: float = Field(..., ge=0, le=14)
    rainfall: float = Field(..., ge=0, le=5000)
    field_id: Optional[int] = None


class SoilAnalyzeRequest(BaseModel):
    nitrogen: float = Field(..., ge=0, le=1000)
    phosphorus: float = Field(..., ge=0, le=500)
    potassium: float = Field(..., ge=0, le=1000)
    ph: float = Field(..., ge=0, le=14)
    electrical_conductivity: Optional[float] = Field(None, ge=0, le=20)
    organic_carbon: Optional[float] = Field(None, ge=0, le=10)
    soil_moisture: Optional[float] = Field(None, ge=0, le=100)
    measurement_source: str = Field("manual_estimate", pattern="^(laboratory|manual_estimate)$")
    field_id: Optional[int] = None


class IrrigationRequest(BaseModel):
    crop: str = Field(..., min_length=2, max_length=80)
    field_area_acres: float = Field(..., gt=0, le=5000)
    soil_type: str = "Loamy"
    growth_stage: str = "mid_season"
    soil_moisture: Optional[float] = Field(None, ge=0, le=100)
    moisture_source: str = Field("estimated", pattern="^(sensor|estimated)$")
    recent_rainfall_mm: float = Field(0.0, ge=0, le=1000)
    forecast_rainfall_mm: float = Field(0.0, ge=0, le=1000)
    reference_et0_mm_day: float = Field(4.5, gt=0.5, le=15.0)
    field_id: Optional[int] = None


class YieldEstimateRequest(BaseModel):
    crop: str = Field(..., min_length=2, max_length=80)
    field_area_acres: float = Field(..., gt=0, le=5000)
    location: str = Field("Davangere, Karnataka", max_length=120)
    season: str = Field("Kharif", max_length=40)
    soil_ph: float = Field(6.8, ge=0, le=14)
    nitrogen_kg_ha: Optional[float] = Field(None, ge=0, le=1000)
    irrigation_available: bool = True
    historical_yield_q_per_acre: Optional[float] = Field(None, gt=0, le=1000)


class AssistantRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1500)
    language: str = Field("en", pattern="^(en|kn)$")


@router.get("/models/status")
def models_status(current_user: dict = Depends(get_current_user)):
    return {
        "plant_disease": disease_model.get_status(),
        "crop_recommendation": crop_model.get_status(),
        "pest_detection": {
            "available": settings.PEST_MODEL_PATH.exists(),
            "model_file": settings.PEST_MODEL_PATH.name,
            "reason": None if settings.PEST_MODEL_PATH.exists() else "No trained pest detection model is integrated yet.",
        },
        "weed_detection": {
            "available": settings.WEED_MODEL_PATH.exists(),
            "model_file": settings.WEED_MODEL_PATH.name,
            "reason": None if settings.WEED_MODEL_PATH.exists() else "No trained weed detection model is integrated yet.",
        },
    }


@router.get("/disease-library")
def disease_library(current_user: dict = Depends(get_current_user)):
    return {"diseases": DISEASE_GUIDANCE}


@router.post("/analyze")
async def analyze_leaf(
    file: UploadFile = File(...),
    field_id: Optional[int] = Form(None),
    current_user: dict = Depends(get_current_user),
):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS or (file.content_type and file.content_type.lower() not in ALLOWED_IMAGE_TYPES):
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload a JPG, PNG, or WebP leaf image.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = settings.UPLOAD_DIR / safe_name
    dest.write_bytes(content)

    try:
        result = disease_model.predict(dest)
    except ValueError as exc:
        dest.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc))

    now = datetime.now(timezone.utc).isoformat()
    guidance = result.get("guidance", {})
    summary_en = (
        f"{guidance.get('disease_en', '')}: {guidance.get('symptoms_en', '')} {guidance.get('prevention_en', '')}".strip()
        if guidance
        else result.get("message", "")
    )
    summary_kn = (
        f"{guidance.get('disease_kn', '')}: {guidance.get('symptoms_kn', '')} {guidance.get('prevention_kn', '')}".strip()
        if guidance
        else ""
    )

    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO disease_scans (
                user_id, field_id, image_filename, model_status, predicted_class, confidence,
                top_predictions_json, is_healthy, summary_en, summary_kn, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                field_id,
                safe_name,
                result["model_status"],
                result.get("predicted_class"),
                result.get("confidence"),
                json.dumps(result.get("top_predictions", [])),
                1 if result.get("is_healthy") else (0 if result.get("is_healthy") is False else None),
                summary_en,
                summary_kn,
                now,
            ),
        )
        scan_id = cur.lastrowid

    result["scan_id"] = scan_id
    result["created_at"] = now
    return result


@router.get("/disease-scans")
def list_disease_scans(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM disease_scans WHERE user_id = ? ORDER BY created_at DESC LIMIT 50",
            (current_user["id"],),
        ).fetchall()
    return {"scans": [dict(r) for r in rows]}


@router.get("/disease-scans/{scan_id}/report")
def download_disease_report(scan_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM disease_scans WHERE id = ? AND user_id = ?",
            (scan_id, current_user["id"]),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    pdf_bytes = generate_disease_report_pdf(dict(row), current_user["full_name"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="disease_report_{scan_id}.pdf"'},
    )


@router.post("/recommend-crop")
def recommend_crop(body: CropRecommendRequest, current_user: dict = Depends(get_current_user)):
    result = crop_model.predict(
        nitrogen=body.nitrogen,
        phosphorus=body.phosphorus,
        potassium=body.potassium,
        temperature=body.temperature,
        humidity=body.humidity,
        ph=body.ph,
        rainfall=body.rainfall,
    )
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO crop_recommendations (
                user_id, field_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
                model_used, recommended_crop, top_predictions_json, explanation, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.field_id,
                body.nitrogen,
                body.phosphorus,
                body.potassium,
                body.temperature,
                body.humidity,
                body.ph,
                body.rainfall,
                result["model_used"],
                result["recommended_crop"],
                json.dumps(result.get("top_predictions", [])),
                result.get("suitability_explanation"),
                now,
            ),
        )
        result["id"] = cur.lastrowid
        result["created_at"] = now
    return result


@router.post("/soil/analyze")
def soil_analyze(body: SoilAnalyzeRequest, current_user: dict = Depends(get_current_user)):
    result = analyze_soil(
        nitrogen=body.nitrogen,
        phosphorus=body.phosphorus,
        potassium=body.potassium,
        ph=body.ph,
        electrical_conductivity=body.electrical_conductivity,
        organic_carbon=body.organic_carbon,
        soil_moisture=body.soil_moisture,
        measurement_source=body.measurement_source,
    )
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO soil_reports (
                user_id, field_id, nitrogen, phosphorus, potassium, ph,
                electrical_conductivity, organic_carbon, soil_moisture, measurement_source, analysis_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.field_id,
                body.nitrogen,
                body.phosphorus,
                body.potassium,
                body.ph,
                body.electrical_conductivity,
                body.organic_carbon,
                body.soil_moisture,
                body.measurement_source,
                json.dumps(result),
                now,
            ),
        )
        result["id"] = cur.lastrowid
        result["created_at"] = now
    return result


@router.post("/irrigation/calculate")
def irrigation_calculate(body: IrrigationRequest, current_user: dict = Depends(get_current_user)):
    result = calculate_irrigation(
        crop=body.crop,
        field_area_acres=body.field_area_acres,
        soil_type=body.soil_type,
        growth_stage=body.growth_stage,
        soil_moisture=body.soil_moisture,
        moisture_source=body.moisture_source,
        recent_rainfall_mm=body.recent_rainfall_mm,
        forecast_rainfall_mm=body.forecast_rainfall_mm,
        reference_et0_mm_day=body.reference_et0_mm_day,
    )
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO irrigation_plans (
                user_id, field_id, crop, field_area_acres, soil_type, growth_stage,
                soil_moisture, moisture_source, recent_rainfall_mm, forecast_rainfall_mm, result_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.field_id,
                body.crop,
                body.field_area_acres,
                body.soil_type,
                body.growth_stage,
                body.soil_moisture,
                body.moisture_source,
                body.recent_rainfall_mm,
                body.forecast_rainfall_mm,
                json.dumps(result),
                now,
            ),
        )
        result["id"] = cur.lastrowid
        result["created_at"] = now
    return result


@router.post("/yield/estimate")
def yield_estimate(body: YieldEstimateRequest, current_user: dict = Depends(get_current_user)):
    return estimate_yield(
        crop=body.crop,
        field_area_acres=body.field_area_acres,
        location=body.location,
        season=body.season,
        soil_ph=body.soil_ph,
        nitrogen_kg_ha=body.nitrogen_kg_ha,
        irrigation_available=body.irrigation_available,
        historical_yield_q_per_acre=body.historical_yield_q_per_acre,
    )





@router.post("/pest-weed/analyze")
async def pest_weed_analyze(
    file: UploadFile = File(...),
    detection_type: str = Form("pest"),
    current_user: dict = Depends(get_current_user),
):
    if detection_type not in ("pest", "weed"):
        raise HTTPException(
            status_code=400,
            detail="Invalid detection type."
        )

    # Weed detection is not integrated yet.
    if detection_type == "weed":
        raise HTTPException(
            status_code=501,
            detail="Weed detection model is not integrated yet. Pest detection is available."
        )

    ext = Path(file.filename or "").suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Upload a JPG, PNG, or WebP image."
        )

    if file.content_type and file.content_type.lower() not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid image content type."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(content) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds maximum upload limit."
        )

    # Save image with a safe unique filename.
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = settings.UPLOAD_DIR / safe_name

    try:
        dest.write_bytes(content)

        # Run the actual YOLO pest detection model.
        detections = detect_pests(str(dest))

        return {
            "available": True,
            "demo": False,
            "status": "success",
            "detection_type": "pest",
            "prediction": detections[0] if detections else None,
            "detections": detections,
            "message": (
                "Pest detection completed successfully."
                if detections
                else "No pests detected. Try a clearer close-up image."
            )
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Pest detection failed. Please check the image and model."
        )

    finally:
        dest.unlink(missing_ok=True)




@router.post("/assistant/chat")
def assistant_chat(body: AssistantRequest, current_user: dict = Depends(get_current_user)):
    try:
        res = answer_farming_question(body.question, body.language)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO assistant_conversations (user_id, language, user_message, assistant_reply, source_type, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (current_user["id"], body.language, body.question.strip(), res["reply"], res["source_type"], now),
        )
    res["created_at"] = now
    return res


@router.get("/assistant/history")
def assistant_history(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM assistant_conversations WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
            (current_user["id"],),
        ).fetchall()
    return {"conversations": [dict(r) for r in rows]}


@router.get("/history")
def analysis_history(current_user: dict = Depends(get_current_user)):
    uid = current_user["id"]
    with db_session() as conn:
        scans = [dict(r) for r in conn.execute("SELECT * FROM disease_scans WHERE user_id = ? ORDER BY created_at DESC LIMIT 20", (uid,)).fetchall()]
        crops = [dict(r) for r in conn.execute("SELECT * FROM crop_recommendations WHERE user_id = ? ORDER BY created_at DESC LIMIT 20", (uid,)).fetchall()]
        soils = [dict(r) for r in conn.execute("SELECT * FROM soil_reports WHERE user_id = ? ORDER BY created_at DESC LIMIT 20", (uid,)).fetchall()]
        irrigations = [dict(r) for r in conn.execute("SELECT * FROM irrigation_plans WHERE user_id = ? ORDER BY created_at DESC LIMIT 20", (uid,)).fetchall()]
    return {
        "disease_scans": scans,
        "crop_recommendations": crops,
        "soil_reports": soils,
        "irrigation_plans": irrigations,
    }
