
from pathlib import Path
from ultralytics import YOLO

MODEL_PATH = Path(__file__).resolve().parent / "best.pt"

# Load the model only if the trained file exists.
model = None

if MODEL_PATH.exists():
    model = YOLO(str(MODEL_PATH))


def detect_pests(image_path: str):
    if model is None:
        raise RuntimeError(
            "Pest detection model is unavailable. "
            "The trained best.pt file has not been added."
        )

    results = model.predict(
        source=image_path,
        conf=0.25,
        verbose=False
    )

    detections = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            detections.append({
                "pest": model.names[class_id],
                "confidence": round(confidence * 100, 2),
                "box": [
                    round(float(value), 2)
                    for value in box.xyxy[0]
                ]
            })

    return detections
