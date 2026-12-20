
import pickle
from pathlib import Path
from typing import Any

import numpy as np

from ..config import settings
from ..knowledge_base import CROP_REFERENCE_PROFILES


CROP_FEATURE_ORDER = [
    "N", "P", "K", "temperature",
    "humidity", "ph", "rainfall",
]


# Additional display information for crops missing
# from the existing knowledge_base.py profiles.
CROP_DISPLAY_OVERRIDES = {
    "jute": {
        "kn": "ಸೆಣಬು (Jute)",
        "season": "Kharif",
    },
}


class CropRecommendationModel:

    def __init__(self, model_path: Path):
        self.model_path = Path(model_path)
        self.model = None
        self.load_error = None
        self._try_load()

    def _try_load(self) -> None:
        if not self.model_path.exists():
            self.load_error = (
                f"Model file not found: {self.model_path.name}"
            )
            return

        try:
            with open(self.model_path, "rb") as file:
                self.model = pickle.load(file)

            if not hasattr(self.model, "predict"):
                raise ValueError(
                    "Loaded model does not support predict()."
                )

            self.load_error = None

        except Exception as exc:
            self.model = None
            self.load_error = (
                f"Could not load crop model: {exc}"
            )

    @property
    def is_available(self) -> bool:
        return self.model is not None

    def get_status(self) -> dict[str, Any]:
        return {
            "available": self.is_available,
            "model_file": self.model_path.name,
            "feature_order": CROP_FEATURE_ORDER,
            "supports_probabilities": bool(
                self.model is not None
                and hasattr(self.model, "predict_proba")
            ),
            "reason": self.load_error,
        }

    def _validate_inputs(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        rainfall: float,
    ) -> np.ndarray:

        values = [
            nitrogen, phosphorus, potassium,
            temperature, humidity, ph, rainfall,
        ]

        try:
            values = [float(value) for value in values]
        except (TypeError, ValueError):
            raise ValueError(
                "All crop recommendation inputs must be numeric."
            )

        if not all(np.isfinite(value) for value in values):
            raise ValueError(
                "Inputs must contain valid finite numbers."
            )

        n, p, k, temp, hum, soil_ph, rain = values

        if min(n, p, k, rain) < 0:
            raise ValueError(
                "N, P, K and rainfall cannot be negative."
            )

        if not 0 <= hum <= 100:
            raise ValueError(
                "Humidity must be between 0 and 100."
            )

        if not 0 <= soil_ph <= 14:
            raise ValueError(
                "Soil pH must be between 0 and 14."
            )

        if not -20 <= temp <= 70:
            raise ValueError(
                "Temperature must be between -20 and 70 °C."
            )

        return np.array([values], dtype=np.float64)

    def predict(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        rainfall: float,
    ) -> dict[str, Any]:

        features = self._validate_inputs(
            nitrogen, phosphorus, potassium,
            temperature, humidity, ph, rainfall,
        )

        if self.is_available:
            return self._ml_prediction(
                features, nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
            )

        return self.agronomic_reference_match(
            nitrogen, phosphorus, potassium,
            temperature, humidity, ph, rainfall,
        )

    def _display_season(self, season: str) -> str:

        season_map = {
            "kharif": "Monsoon",
            "rabi": "Winter",
            "summer": "Summer",
            "annual": "Year-round",
            "perennial": "Year-round",
            "all seasons": "All seasons",
        }

        parts = [
            part.strip()
            for part in season.split("/")
        ]

        return " / ".join(
            season_map.get(part.lower(), part)
            for part in parts
        )

    def _ml_prediction(
        self,
        features: np.ndarray,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        rainfall: float,
    ) -> dict[str, Any]:

        prediction = str(
            self.model.predict(features)[0]
        )

        top_predictions = [{
            "crop": prediction,
            "probability": None,
        }]

        if (
            hasattr(self.model, "predict_proba")
            and hasattr(self.model, "classes_")
        ):
            probabilities = np.asarray(
                self.model.predict_proba(features)[0],
                dtype=float,
            )

            classes = list(self.model.classes_)

            if (
                len(probabilities) == len(classes)
                and np.all(np.isfinite(probabilities))
            ):
                indices = np.argsort(probabilities)[::-1][:3]

                top_predictions = [
                    {
                        "crop": str(classes[int(index)]),
                        "probability": round(
                            float(probabilities[int(index)]), 4
                        ),
                    }
                    for index in indices
                ]

                if top_predictions:
                    prediction = top_predictions[0]["crop"]

        crop_key = prediction.lower()

        profile = CROP_REFERENCE_PROFILES.get(
            crop_key, {}
        )

        # Apply additional display information when available.
        display_info = CROP_DISPLAY_OVERRIDES.get(
            crop_key, {}
        )

        crop_kn = display_info.get(
            "kn",
            profile.get("kn", prediction)
        )

        season = display_info.get(
            "season",
            profile.get("season", "Varies by region")
        )

        return {
            "model_status": "active",
            "ml_model_available": True,
            "model_used": self.model_path.name,
            "recommended_crop": prediction,
            "crop_kn": crop_kn,
            "season": (
                "Monsoon (Kharif; varies by region)"
                if crop_key == "jute"
                else self._display_season(season)
            ),
            "top_predictions": top_predictions,
            "suitability_explanation": self._build_suitability_text(
                prediction, nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
            ),
            "notice": None,
        }

    def agronomic_reference_match(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        rainfall: float,
    ) -> dict[str, Any]:

        inputs = {
            "N": nitrogen,
            "P": phosphorus,
            "K": potassium,
            "temp": temperature,
            "humidity": humidity,
            "ph": ph,
            "rainfall": rainfall,
        }

        scored = []

        for crop_name, ranges in CROP_REFERENCE_PROFILES.items():

            if not all(key in ranges for key in inputs):
                continue

            feature_scores = {}
            matched = 0

            for key, value in inputs.items():
                low, high = ranges[key]
                midpoint = (low + high) / 2
                half_range = (high - low) / 2

                distance = (
                    abs(float(value) - midpoint) / half_range
                )

                score = max(
                    0.0,
                    1.0 - distance / 2.0
                )

                feature_scores[key] = round(score, 3)

                if low <= value <= high:
                    matched += 1

            average_score = round(
                sum(feature_scores.values()) / len(inputs),
                4
            )

            scored.append({
                "crop": crop_name.title(),
                "crop_kn": ranges.get("kn", crop_name),
                "season": self._display_season(
                    ranges.get("season", "Varies by region")
                ),
                "agronomic_match_score": average_score,
                "matched_parameters": matched,
                "total_parameters": len(inputs),
                "feature_scores": feature_scores,
            })

        if not scored:
            raise RuntimeError(
                "No valid crop reference profiles available."
            )

        scored.sort(
            key=lambda item: (
                item["agronomic_match_score"],
                item["matched_parameters"],
            ),
            reverse=True,
        )

        best = scored[0]

        return {
            "model_status": (
                "unavailable_using_agronomic_reference"
            ),
            "ml_model_available": False,
            "model_used": "range_centre_suitability_heuristic",
            "recommended_crop": best["crop"],
            "crop_kn": best["crop_kn"],
            "season": best["season"],
            "top_predictions": [
                {
                    **item,
                    "probability": None,
                }
                for item in scored[:3]
            ],
            "notice": (
                "Trained crop_model.pkl is unavailable. "
                "Results use configured crop reference ranges "
                "and a range-centre heuristic. Scores are not "
                "prediction probabilities or validated yield estimates."
            ),
            "suitability_explanation": self._build_suitability_text(
                best["crop"], nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
            ),
        }

    def _build_suitability_text(
        self,
        crop: str,
        n: float,
        p: float,
        k: float,
        temp: float,
        hum: float,
        ph: float,
        rain: float,
    ) -> str:

        return (
            f"Evaluated {crop} using N={n} kg/ha, "
            f"P={p} kg/ha, K={k} kg/ha, "
            f"pH={ph}, temperature={temp}°C, "
            f"humidity={hum}%, rainfall={rain} mm."
        )


crop_model = CropRecommendationModel(
    settings.CROP_MODEL_PATH
)
