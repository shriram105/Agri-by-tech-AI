
from typing import Any, Optional


# Reference baseline yield ranges in quintals per acre.
# These are illustrative agricultural reference ranges,
# not guaranteed yields or live government statistics.


# Indicative baseline yield ranges in quintals per acre.
# Values are approximate reference ranges, not guaranteed production.

BASELINE_YIELDS_Q_PER_ACRE = {
    # Cereal crops
    "rice": (16.0, 26.0),
    "maize": (15.0, 28.0),
    "wheat": (12.0, 20.0),
    "ragi": (7.0, 14.0),
    "jowar": (6.0, 12.0),
    "bajra": (6.0, 12.0),
    "barley": (10.0, 18.0),
    "foxtail_millet": (5.0, 10.0),

    # Pulses
    "chickpea": (5.0, 10.0),
    "pigeonpea": (4.5, 9.5),
    "green_gram": (3.0, 6.0),
    "black_gram": (3.0, 6.0),
    "lentil": (4.0, 7.0),
    "cowpea": (3.0, 7.0),
    "field_pea": (5.0, 9.0),

    # Oilseed crops
    "groundnut": (6.0, 13.0),
    "soybean": (5.0, 10.0),
    "sunflower": (4.0, 8.0),
    "mustard": (4.0, 8.0),
    "sesame": (2.0, 4.0),
    "castor": (4.0, 8.0),
    "safflower": (3.0, 6.0),

    # Commercial crops
    "sugarcane": (320.0, 480.0),
    "cotton": (6.0, 12.0),
    "jute": (8.0, 15.0),
    "tobacco": (4.0, 8.0),

    # Vegetables
    "tomato": (90.0, 160.0),
    "potato": (75.0, 135.0),
    "onion": (60.0, 110.0),
    "chilli": (15.0, 30.0),
    "brinjal": (60.0, 110.0),
    "cabbage": (70.0, 120.0),
    "cauliflower": (50.0, 90.0),
    "okra": (25.0, 45.0),
    "carrot": (50.0, 90.0),
    "beans": (25.0, 45.0),
    "cucumber": (50.0, 90.0),
    "pumpkin": (50.0, 100.0),

    # Fruits
    "banana": (100.0, 180.0),
    "mango": (25.0, 60.0),
    "papaya": (80.0, 150.0),
    "grapes": (35.0, 70.0),
    "pomegranate": (25.0, 50.0),
    "watermelon": (80.0, 140.0),
    "orange": (30.0, 60.0),
    "guava": (35.0, 70.0),
}


CROP_ALIASES = {
    "paddy": "rice",
    "corn": "maize",
    "finger millet": "ragi",
    "gram": "chickpea",
    "red gram": "pigeonpea",
    "tur": "pigeonpea",
    "ground nut": "groundnut",
}


def estimate_yield(
    crop: str,
    field_area_acres: float,
    location: str,
    season: str,
    soil_ph: float = 6.8,
    nitrogen_kg_ha: Optional[float] = None,
    irrigation_available: bool = True,
    historical_yield_q_per_acre: Optional[float] = None,
) -> dict[str, Any]:

    # -------------------------------
    # 1. INPUT VALIDATION
    # -------------------------------

    if not isinstance(crop, str) or not crop.strip():
        raise ValueError("Please select a valid crop.")

    try:
        field_area_acres = float(field_area_acres)
        soil_ph = float(soil_ph)
    except (TypeError, ValueError):
        raise ValueError("Area and soil pH must be valid numbers.")

    if field_area_acres <= 0:
        raise ValueError("Field area must be greater than zero.")

    if not 0 <= soil_ph <= 14:
        raise ValueError("Soil pH must be between 0 and 14.")

    if nitrogen_kg_ha is not None:
        nitrogen_kg_ha = float(nitrogen_kg_ha)
        if nitrogen_kg_ha < 0:
            raise ValueError("Nitrogen value cannot be negative.")

    if historical_yield_q_per_acre is not None:
        historical_yield_q_per_acre = float(
            historical_yield_q_per_acre
        )
        if historical_yield_q_per_acre <= 0:
            raise ValueError(
                "Historical yield must be greater than zero."
            )

    # -------------------------------
    # 2. CROP SELECTION
    # -------------------------------

    crop_key = crop.strip().lower()
    crop_key = CROP_ALIASES.get(crop_key, crop_key)

    if crop_key not in BASELINE_YIELDS_Q_PER_ACRE:
        raise ValueError(
            f"Yield estimation is not available for '{crop}'. "
            f"Supported crops: {', '.join(BASELINE_YIELDS_Q_PER_ACRE.keys())}"
        )

    low_q, high_q = BASELINE_YIELDS_Q_PER_ACRE[crop_key]
    mid_q = (low_q + high_q) / 2

    factors = []
    multiplier = 1.0

    # -------------------------------
    # 3. SOIL pH ADJUSTMENT
    # -------------------------------

    if 6.0 <= soil_ph <= 7.5:
        factors.append(
            "Soil pH is within the reference range (6.0–7.5)."
        )

    elif 5.5 <= soil_ph < 6.0 or 7.5 < soil_ph <= 8.2:
        multiplier *= 0.92
        factors.append(
            "Soil pH is slightly outside the reference range. "
            "An illustrative 8% reduction is applied."
        )

    else:
        multiplier *= 0.80
        factors.append(
            "Soil pH is highly acidic or alkaline. "
            "An illustrative 20% reduction is applied."
        )

    # -------------------------------
    # 4. IRRIGATION ADJUSTMENT
    # -------------------------------

    if irrigation_available:
        multiplier *= 1.05
        factors.append(
            "Irrigation is available. "
            "An illustrative 5% adjustment is applied."
        )
    else:
        multiplier *= 0.85
        factors.append(
            "Rainfed cultivation may experience moisture stress. "
            "An illustrative 15% reduction is applied."
        )

    # -------------------------------
    # 5. NITROGEN INFORMATION
    # -------------------------------

    if nitrogen_kg_ha is not None:
        if nitrogen_kg_ha < 200:
            multiplier *= 0.90
            factors.append(
                "Nitrogen input is below the estimator's "
                "general reference threshold. An illustrative 10% "
                "reduction is applied."
            )
        else:
            factors.append(
                "Nitrogen input is at or above the estimator's "
                "general reference threshold."
            )
    else:
        factors.append(
            "Nitrogen information was not provided."
        )

    # -------------------------------
    # 6. LOCATION AND SEASON
    # -------------------------------

    location = str(location or "Not specified").strip()
    season = str(season or "Not specified").strip()

    factors.append(
        f"Location recorded: {location}. "
        "No location-specific yield adjustment is applied."
    )

    factors.append(
        f"Season recorded: {season}. "
        "No season-specific yield adjustment is applied."
    )

    # -------------------------------
    # 7. BASELINE ESTIMATION
    # -------------------------------

    adjusted_baseline = mid_q * multiplier

    # Blend with historical yield if available.
    if historical_yield_q_per_acre is not None:
        estimated_per_acre = (
            adjusted_baseline * 0.40
            + historical_yield_q_per_acre * 0.60
        )

        factors.append(
            "Estimate is blended using 40% adjusted baseline "
            "and 60% supplied historical yield."
        )
    else:
        estimated_per_acre = adjusted_baseline

    estimated_per_acre = round(estimated_per_acre, 2)

    # -------------------------------
    # 8. ESTIMATED YIELD RANGE
    # -------------------------------

    range_low = round(
        max(low_q * 0.75, estimated_per_acre * 0.85), 2
    )

    range_high = round(
        max(range_low, min(high_q * 1.15, estimated_per_acre * 1.15)),
        2
    )

    total_yield = round(
        estimated_per_acre * field_area_acres, 2
    )

    total_min = round(range_low * field_area_acres, 2)
    total_max = round(range_high * field_area_acres, 2)

    # -------------------------------
    # 9. FINAL RESPONSE
    # -------------------------------

    return {
        "success": True,
        "status": "baseline_estimate",
        "method": "transparent_baseline_agronomic_estimator",
        "ml_model_used": False,

        "crop": crop,
        "normalized_crop": crop_key,
        "location": location,
        "season": season,

        "field_area_acres": field_area_acres,
        "soil_ph": soil_ph,
        "nitrogen_kg_ha": nitrogen_kg_ha,
        "irrigation_available": irrigation_available,

        "estimated_yield_per_acre": estimated_per_acre,
        "total_estimated_yield": total_yield,
        "unit": "quintals",

        "range_per_acre": {
            "min": range_low,
            "max": range_high,
        },

        "total_range": {
            "min": total_min,
            "max": total_max,
        },

        "factors": factors,

        "limitations": (
            "This is a baseline formula-based estimate, not a trained "
            "Machine Learning prediction. Reference yield ranges and "
            "adjustment percentages are illustrative. Actual production "
            "depends on crop variety, soil nutrients, rainfall, irrigation, "
            "pest pressure, farming practices and local conditions."
        ),
    }
