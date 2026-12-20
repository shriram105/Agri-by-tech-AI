from pathlib import Path
from typing import Any
import numpy as np
from PIL import Image, UnidentifiedImageError

from ..config import settings
from ..knowledge_base import DISEASE_GUIDANCE, PLANTVILLAGE_CLASSES

try:
    import onnxruntime as ort
except ImportError:  # pragma: no cover
    ort = None


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals)


def _format_label(raw_label: str) -> str:
    return raw_label.replace("___", " — ").replace("_", " ")


def _build_guidance(raw_label: str) -> dict[str, Any]:
    if raw_label in DISEASE_GUIDANCE:
        return DISEASE_GUIDANCE[raw_label]
    is_healthy = raw_label.lower().endswith("healthy")
    crop_part = raw_label.split("___")[0].replace("_", " ")
    disease_part = raw_label.split("___")[-1].replace("_", " ")
    if is_healthy:
        return {
            "crop_en": crop_part,
            "crop_kn": crop_part,
            "disease_en": "Healthy Leaf",
            "disease_kn": "ಆರೋಗ್ಯಕರ ಎಲೆ (Healthy)",
            "symptoms_en": "No visible disease lesions detected in the leaf sample.",
            "symptoms_kn": "ಎಲೆಯ ಮಾದರಿಯಲ್ಲಿ ಯಾವುದೇ ರೋಗದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿಲ್ಲ.",
            "causes_en": "N/A (Healthy)",
            "causes_kn": "ಅನ್ವಯಿಸುವುದಿಲ್ಲ (ಆರೋಗ್ಯಕರ)",
            "prevention_en": "Continue balanced nutrition, proper spacing, and periodic field scouting.",
            "prevention_kn": "ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ, ಸರಿಯಾದ ಅಂತರ ಮತ್ತು ನಿಯಮಿತ ಹೊಲ ಪರಿಶೀಲನೆ ಮುಂದುವರಿಸಿ.",
            "treatment_en": "No treatment required.",
            "treatment_kn": "ಯಾವುದೇ ಚಿಕಿತ್ಸೆ ಅಗತ್ಯವಿಲ್ಲ.",
        }
    return {
        "crop_en": crop_part,
        "crop_kn": crop_part,
        "disease_en": disease_part,
        "disease_kn": disease_part,
        "symptoms_en": f"Detected visual pattern consistent with {disease_part} on {crop_part}.",
        "symptoms_kn": f"{crop_part} ಬೆಳೆಯಲ್ಲಿ {disease_part} ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ.",
        "causes_en": "Fungal, bacterial, or viral plant pathogen depending on field conditions.",
        "causes_kn": "ಹವಾಮಾನ ಮತ್ತು ಹೊಲದ ಪರಿಸ್ಥಿತಿಗೆ ಅನುಗುಣವಾಗಿ ಶಿಲೀಂಧ್ರ, ಬ್ಯಾಕ್ಟೀರಿಯಾ ಅಥವಾ ವೈರಸ್ ಸೋಂಕು.",
        "prevention_en": "Remove affected leaves, avoid overhead irrigation, and practice crop rotation.",
        "prevention_kn": "ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ, ಮೇಲಿನಿಂದ ನೀರು ಹಾಯಿಸಬೇಡಿ ಮತ್ತು ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ.",
        "treatment_en": "Consult your nearest Krishi Vigyan Kendra (KVK) or agricultural officer before applying any pesticide or fungicide.",
        "treatment_kn": "ಯಾವುದೇ ಔಷಧಿ ಸಿಂಪಡಿಸುವ ಮುನ್ನ ಹತ್ತಿರದ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (KVK) ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    }


class PlantDiseaseModel:
    def __init__(self, model_path: Path):
        self.model_path = model_path
        self.session = None
        self.input_name = None
        self.input_shape = None
        self.load_error = None
        self._try_load()

    def _try_load(self) -> None:
        if ort is None:
            self.load_error = "onnxruntime is not installed."
            return
        if not self.model_path.exists():
            self.load_error = f"Model file not found at {self.model_path.name}."
            return
        try:
            self.session = ort.InferenceSession(str(self.model_path), providers=["CPUExecutionProvider"])
            inp = self.session.get_inputs()[0]
            self.input_name = inp.name
            self.input_shape = inp.shape
            self.load_error = None
        except Exception as exc:
            self.session = None
            self.load_error = f"Failed to load ONNX model: {exc}"

    @property
    def is_available(self) -> bool:
        return self.session is not None

    def get_status(self) -> dict[str, Any]:
        return {
            "available": self.is_available,
            "model_file": self.model_path.name,
            "input_shape": self.input_shape,
            "num_classes": len(PLANTVILLAGE_CLASSES),
            "reason": self.load_error,
        }

    def predict(self, image_path: Path) -> dict[str, Any]:
        try:
            with Image.open(image_path) as img:
                rgb = img.convert("RGB")
                width, height = rgb.size
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError(f"Invalid or corrupted image file: {exc}")

        if not self.is_available:
            return {
                "model_status": "unavailable",
                "available": False,
                "image_dimensions": {"width": width, "height": height},
                "message": (
                    "Plant disease ONNX model is not loaded. Place 'plantvillage_efficientnet.onnx' "
                    "in models/plantvillage/ to enable real leaf disease inference. "
                    "No simulated or hardcoded predictions are generated."
                ),
            }

        # Determine layout (NCHW vs NHWC) and target spatial size
        shape = self.input_shape or [1, 3, 224, 224]
        is_nhwc = len(shape) == 4 and shape[-1] == 3
        target_h = int(shape[1]) if (is_nhwc and isinstance(shape[1], int)) else (
            int(shape[2]) if (len(shape) == 4 and isinstance(shape[2], int)) else 224
        )
        target_w = int(shape[2]) if (is_nhwc and isinstance(shape[2], int)) else (
            int(shape[3]) if (len(shape) == 4 and isinstance(shape[3], int)) else 224
        )

        with Image.open(image_path) as img:
            resized = img.convert("RGB").resize((target_w, target_h), Image.Resampling.BILINEAR)
            arr = np.asarray(resized, dtype=np.float32) / 255.0

        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        arr = (arr - mean) / std
        if not is_nhwc:
            arr = np.transpose(arr, (2, 0, 1))
        tensor = np.expand_dims(arr, axis=0).astype(np.float32)

        outputs = self.session.run(None, {self.input_name: tensor})
        raw_scores = np.squeeze(outputs[0]).astype(np.float64)
        if raw_scores.size != len(PLANTVILLAGE_CLASSES):
            raise RuntimeError(
                f"Model returned {raw_scores.size} classes, "
                f"but {len(PLANTVILLAGE_CLASSES)} class labels are configured."
            )

        # Ensure valid probability distribution (never assume logits are already softmaxed)
        if np.any(raw_scores < 0) or not np.isclose(np.sum(raw_scores), 1.0, atol=1e-2):
            probs = _softmax(raw_scores)
        else:
            probs = raw_scores / np.sum(raw_scores)

        top_indices = np.argsort(probs)[::-1][:3]
        top_predictions = []
        for idx in top_indices:
            idx_int = int(idx)
            raw_label = PLANTVILLAGE_CLASSES[idx_int] if idx_int < len(PLANTVILLAGE_CLASSES) else f"Class_{idx_int}"
            top_predictions.append({
                "class_index": idx_int,
                "raw_label": raw_label,
                "display_label": _format_label(raw_label),
                "confidence": round(float(probs[idx_int]), 4),
            })

        best = top_predictions[0]
        is_healthy = best["raw_label"].lower().endswith("healthy")
        uncertainty_warning = None
        if best["confidence"] < 0.70:
            uncertainty_warning = (
                "Low model confidence (<70%). Capture a clearer, well-lit close-up of a single leaf "
                "and consult a local agricultural expert before taking treatment action."
            )

        return {
            "model_status": "active",
            "available": True,
            "image_dimensions": {"width": width, "height": height},
            "predicted_class": best["display_label"],
            "raw_label": best["raw_label"],
            "confidence": best["confidence"],
            "is_healthy": is_healthy,
            "top_predictions": top_predictions,
            "uncertainty_warning": uncertainty_warning,
            "disclaimer": "AI prediction is decision support only, not a guaranteed laboratory diagnosis.",
            "guidance": _build_guidance(best["raw_label"]),
        }


disease_model = PlantDiseaseModel(settings.PLANT_DISEASE_MODEL_PATH)
