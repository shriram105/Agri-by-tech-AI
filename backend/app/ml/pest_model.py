
from pathlib import Path
from ultralytics import YOLO

MODEL_PATH = Path(__file__).resolve().parent / "best.pt"

# Load the trained pest detection model
model = YOLO(str(MODEL_PATH))


def detect_pests(image_path: str):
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
