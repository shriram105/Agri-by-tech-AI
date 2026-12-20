from typing import Any, Optional


def analyze_soil(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ph: float,
    electrical_conductivity: Optional[float] = None,
    organic_carbon: Optional[float] = None,
    soil_moisture: Optional[float] = None,
    measurement_source: str = "manual_estimate",
) -> dict[str, Any]:
    """Classify soil parameters using Indian Soil Health Card (SHC) / ICAR standard thresholds."""
    # Nitrogen (kg/ha): Low <280, Medium 280-560, High >560
    n_status = "Low" if nitrogen < 280 else ("Medium" if nitrogen <= 560 else "High")
    # Phosphorus (kg/ha): Low <10, Medium 10-25, High >25
    p_status = "Low" if phosphorus < 10 else ("Medium" if phosphorus <= 25 else "High")
    # Potassium (kg/ha): Low <110, Medium 110-280, High >280
    k_status = "Low" if potassium < 110 else ("Medium" if potassium <= 280 else "High")

    # pH interpretation
    if ph < 5.5:
        ph_status = "Strongly Acidic"
        ph_guidance = "Consider agricultural lime (CaCO3) based on soil buffering test; avoid acid-forming fertilizers."
    elif ph < 6.0:
        ph_status = "Moderately Acidic"
        ph_guidance = "Slightly acidic; monitor phosphorus availability and apply organic compost."
    elif ph <= 7.5:
        ph_status = "Neutral (Optimal)"
        ph_guidance = "Optimal pH range for most field and horticultural crops."
    elif ph <= 8.5:
        ph_status = "Moderately Alkaline"
        ph_guidance = "Use organic manure/compost and monitor zinc/iron availability."
    else:
        ph_status = "Strongly Alkaline / Sodic"
        ph_guidance = "Consider gypsum application with proper drainage and green manuring after lab verification."

    ec_status = None
    if electrical_conductivity is not None:
        if electrical_conductivity < 1.0:
            ec_status = "Normal (Non-saline)"
        elif electrical_conductivity <= 2.0:
            ec_status = "Critical for sensitive crops"
        else:
            ec_status = "Saline (Requires leaching/salt-tolerant crops)"

    oc_status = None
    if organic_carbon is not None:
        if organic_carbon < 0.5:
            oc_status = "Low"
        elif organic_carbon <= 0.75:
            oc_status = "Medium"
        else:
            oc_status = "High"

    recommendations = []
    if n_status == "Low":
        recommendations.append("Nitrogen is low: incorporate farmyard manure (FYM), green manure, or split urea/neem-coated urea doses.")
    if p_status == "Low":
        recommendations.append("Phosphorus is low: apply basal SSP/DAP near root zone; phosphate-solubilizing bacteria (PSB) can aid uptake.")
    if k_status == "Low":
        recommendations.append("Potassium is low: supplement with MOP (Muriate of Potash) or potassium-rich crop residue compost.")
    if oc_status == "Low":
        recommendations.append("Organic carbon is low: add well-decomposed compost, vermicompost, or practice residue mulching.")
    if not recommendations:
        recommendations.append("Primary NPK levels are medium to high. Maintain soil health with regular organic matter additions.")

    missing_params = []
    if electrical_conductivity is None:
        missing_params.append("Electrical Conductivity (EC)")
    if organic_carbon is None:
        missing_params.append("Organic Carbon (OC)")
    if soil_moisture is None:
        missing_params.append("Soil Moisture")

    return {
        "measurement_source": measurement_source,
        "measurement_label": (
            "Measured Laboratory Report" if measurement_source == "laboratory" else "Manually Entered Estimate"
        ),
        "nutrients": {
            "nitrogen": {"value": nitrogen, "unit": "kg/ha", "status": n_status},
            "phosphorus": {"value": phosphorus, "unit": "kg/ha", "status": p_status},
            "potassium": {"value": potassium, "unit": "kg/ha", "status": k_status},
        },
        "ph": {"value": ph, "status": ph_status, "guidance": ph_guidance},
        "optional_parameters": {
            "electrical_conductivity": {"value": electrical_conductivity, "unit": "dS/m", "status": ec_status},
            "organic_carbon": {"value": organic_carbon, "unit": "%", "status": oc_status},
            "soil_moisture": {"value": soil_moisture, "unit": "%"},
        },
        "missing_parameters": missing_params,
        "recommendations": recommendations,
        "limitation_notice": (
            "NPK and pH alone do not constitute a complete soil-health assessment. "
            "Micronutrients (Zinc, Boron, Iron, Sulphur), soil texture, and microbial activity require a full Soil Health Card lab analysis."
        ),
    }
