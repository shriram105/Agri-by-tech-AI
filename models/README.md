# Placing ML Model Files

This repository does not fabricate ML predictions. To enable live ML inference:

1. **Plant Disease Model (ONNX)**:
   Place your trained EfficientNet ONNX file at:
   `models/plantvillage/plantvillage_efficientnet.onnx`

2. **Crop Recommendation Model (Pickle)**:
   Place your trained scikit-learn model file at:
   `crop_model.pkl` (in the project root) with feature order:
   `["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]`.

3. **Pest & Weed Models (Optional)**:
   Place ONNX models at `models/pest_detector.onnx` and `models/weed_detector.onnx`.

