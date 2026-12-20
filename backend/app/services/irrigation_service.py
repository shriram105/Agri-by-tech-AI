from typing import Any, Optional

# FAO-56 approximate crop coefficients (Kc) by growth stage
CROP_KC = {
    "rice": {"initial": 1.05, "development": 1.15, "mid_season": 1.20, "late_season": 0.90},
    "maize": {"initial": 0.30, "development": 0.75, "mid_season": 1.20, "late_season": 0.60},
    "tomato": {"initial": 0.60, "development": 0.85, "mid_season": 1.15, "late_season": 0.80},
    "potato": {"initial": 0.50, "development": 0.80, "mid_season": 1.15, "late_season": 0.75},
    "cotton": {"initial": 0.35, "development": 0.75, "mid_season": 1.20, "late_season": 0.70},
    "groundnut": {"initial": 0.40, "development": 0.75, "mid_season": 1.15, "late_season": 0.60},
    "sugarcane": {"initial": 0.40, "development": 0.85, "mid_season": 1.25, "late_season": 0.75},
    "ragi": {"initial": 0.35, "development": 0.70, "mid_season": 1.05, "late_season": 0.50},
    "chickpea": {"initial": 0.40, "development": 0.75, "mid_season": 1.00, "late_season": 0.35},
    "banana": {"initial": 0.50, "development": 0.85, "mid_season": 1.15, "late_season": 1.00},
}

SOIL_RETENTION = {
    "sandy": {"interval_days": 3, "efficiency": 0.70, "note": "Low water-holding capacity; frequent light irrigation recommended."},
    "red loam": {"interval_days": 5, "efficiency": 0.80, "note": "Moderate retention and good drainage."},
    "loamy": {"interval_days": 5, "efficiency": 0.82, "note": "Balanced water retention and aeration."},
    "clay": {"interval_days": 7, "efficiency": 0.85, "note": "High water retention; avoid waterlogging."},
    "black cotton": {"interval_days": 7, "efficiency": 0.85, "note": "High swelling/retention capacity; monitor root-zone aeration."},
}


def calculate_irrigation(
    crop: str,
    field_area_acres: float,
    soil_type: str,
    growth_stage: str,
    soil_moisture: Optional[float] = None,
    moisture_source: str = "estimated",
    recent_rainfall_mm: float = 0.0,
    forecast_rainfall_mm: float = 0.0,
    reference_et0_mm_day: float = 4.5,
) -> dict[str, Any]:
    crop_key = crop.strip().lower()
    stage_key = growth_stage.strip().lower().replace(" ", "_")
    soil_key = soil_type.strip().lower()

    kc_map = CROP_KC.get(crop_key, {"initial": 0.45, "development": 0.80, "mid_season": 1.10, "late_season": 0.65})
    kc = kc_map.get(stage_key, 1.0)
    soil_info = SOIL_RETENTION.get(soil_key, SOIL_RETENTION["loamy"])

    # Daily and 7-day crop evapotranspiration (ETc = ET0 * Kc)
    daily_etc_mm = round(reference_et0_mm_day * kc, 2)
    weekly_etc_mm = round(daily_etc_mm * 7.0, 2)

    # Effective rainfall (~75% of recent + 60% of forecast above 5mm)
    effective_recent = recent_rainfall_mm * 0.75
    effective_forecast = max(0.0, forecast_rainfall_mm - 5.0) * 0.60
    effective_rain_mm = round(effective_recent + effective_forecast, 2)

    net_irrigation_mm = max(0.0, round(weekly_etc_mm - effective_rain_mm, 2))

    # Optional moisture adjustment
    moisture_note = "No measured soil moisture provided; schedule relies on ET0/Kc balance."
    if soil_moisture is not None:
        src_label = "sensor-measured" if moisture_source == "sensor" else "manually estimated"
        if soil_moisture >= 75:
            net_irrigation_mm = round(net_irrigation_mm * 0.5, 2)
            moisture_note = f"Based on {src_label} soil moisture ({soil_moisture}%), root zone is well hydrated; irrigation reduced by 50%."
        elif soil_moisture <= 30:
            moisture_note = f"Based on {src_label} soil moisture ({soil_moisture}%), root zone is dry; prioritize timely irrigation."
        else:
            moisture_note = f"Based on {src_label} soil moisture ({soil_moisture}%), moisture is moderate."

    # 1 acre = 4046.86 m²; 1 mm over 1 m² = 1 liter
    area_sq_m = field_area_acres * 4046.86
    net_liters = round(net_irrigation_mm * area_sq_m, 0)
    gross_liters = round(net_liters / soil_info["efficiency"], 0)

    if net_irrigation_mm <= 2.0:
        schedule_guidance = "Skip irrigation for the next 3–5 days; rainfall satisfies current crop water demand."
    else:
        schedule_guidance = (
            f"Apply ~{round(net_irrigation_mm / max(1, round(7 / soil_info['interval_days'])), 1)} mm per event "
            f"every {soil_info['interval_days']} days during early morning or evening."
        )

    return {
        "crop": crop,
        "growth_stage": growth_stage,
        "field_area_acres": field_area_acres,
        "soil_type": soil_type,
        "moisture_source": moisture_source if soil_moisture is not None else "not_provided",
        "kc_used": kc,
        "reference_et0_mm_day": reference_et0_mm_day,
        "daily_crop_water_req_mm": daily_etc_mm,
        "weekly_crop_water_req_mm": weekly_etc_mm,
        "effective_rainfall_mm": effective_rain_mm,
        "net_irrigation_req_mm_week": net_irrigation_mm,
        "net_volume_liters_week": net_liters,
        "gross_volume_liters_week": gross_liters,
        "application_efficiency": soil_info["efficiency"],
        "schedule_guidance": schedule_guidance,
        "moisture_note": moisture_note,
        "soil_note": soil_info["note"],
        "assumptions": [
            f"Uses FAO-56 crop coefficient Kc={kc} for {crop} ({growth_stage}).",
            f"Assumes baseline reference evapotranspiration ET0={reference_et0_mm_day} mm/day.",
            "Effective rainfall estimated at 75% of recent rainfall and 60% of forecast rainfall above 5 mm.",
            "Advisory calculation only — does not control physical irrigation valves or pumps.",
        ],
    }
