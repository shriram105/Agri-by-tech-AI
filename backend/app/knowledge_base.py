"""Curated bilingual (English & Kannada) agricultural knowledge base for Agri by tech-AI."""

PLANTVILLAGE_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

DISEASE_GUIDANCE = {
    "Tomato___Early_blight": {
        "crop_en": "Tomato",
        "crop_kn": "ಟೊಮೆಟೊ",
        "disease_en": "Early Blight (Alternaria solani)",
        "disease_kn": "ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ (Early Blight)",
        "symptoms_en": "Dark brown concentric-ring spots ('target-board' lesions) on older lower leaves, with yellowing around lesions.",
        "symptoms_kn": "ಹಳೆಯ ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ಗಾಢ ಕಂದು ಬಣ್ಣದ ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು ಮತ್ತು ಸುತ್ತಲೂ ಹಳದಿ ಬಣ್ಣ ಕಾಣಿಸುತ್ತದೆ.",
        "causes_en": "Fungal pathogen Alternaria solani favored by warm temperatures (24-29°C), high humidity, and overhead irrigation.",
        "causes_kn": "ಬೆಚ್ಚಗಿನ ವಾತಾವರಣ (24-29°C) ಮತ್ತು ಹೆಚ್ಚಿನ ತೇವಾಂಶದಲ್ಲಿ ಆಲ್ಟರ್ನೇರಿಯಾ ಸೊಲಾನಿ ಶಿಲೀಂಧ್ರದಿಂದ ಹರಡುತ್ತದೆ.",
        "prevention_en": "Use disease-free seeds, practice 2-3 year crop rotation, mulch soil to reduce splash, and avoid overhead watering.",
        "prevention_kn": "ರೋಗಮುಕ್ತ ಬೀಜಗಳನ್ನು ಬಳಸಿ, ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ, ಮಲ್ಚಿಂಗ್ ಬಳಸಿ ಹಾಗೂ ಮೇಲಿನಿಂದ ನೀರು ಸಿಂಪಡಿಸುವುದನ್ನು ತಪ್ಪಿಸಿ.",
        "treatment_en": "Prune heavily infected lower leaves. Consult a local Krishi Vigyan Kendra (KVK) or agricultural officer before applying any labeled copper or mancozeb-based fungicide.",
        "treatment_kn": "ಸೋಂಕಿತ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ. ಶಿಲೀಂಧ್ರನಾಶಕ ಸಿಂಪಡಿಸುವ ಮುನ್ನ ಸ್ಥಳೀಯ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (KVK) ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    },
    "Tomato___Late_blight": {
        "crop_en": "Tomato",
        "crop_kn": "ಟೊಮೆಟೊ",
        "disease_en": "Late Blight (Phytophthora infestans)",
        "disease_kn": "ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ (Late Blight)",
        "symptoms_en": "Water-soaked pale green to dark brown irregular patches on leaves and stems, often with white downy growth underneath in humid weather.",
        "symptoms_kn": "ಎಲೆ ಮತ್ತು ಕಾಂಡಗಳ ಮೇಲೆ ನೀರಿನಿಂದ ನೆನೆದಂತಹ ಕಂದು-ಕಪ್ಪು ಕಲೆಗಳು ಹಾಗೂ ತೇವಾಂಶದಲ್ಲಿ ಎಲೆಯ ಕೆಳಭಾಗದಲ್ಲಿ ಬಿಳಿ ಬೂಷ್ಟು ಕಾಣಿಸುತ್ತದೆ.",
        "causes_en": "Oomycete Phytophthora infestans spreading rapidly during cool, wet, cloudy weather.",
        "causes_kn": "ತಂಪಾದ, ಮೋಡಕವಿದ ಮತ್ತು ಮಳೆಯ ವಾತಾವರಣದಲ್ಲಿ ಫೈಟೋಫ್ತೋರಾ ಇನ್ಫೆಸ್ಟಾನ್ಸ್‌ನಿಂದ ವೇಗವಾಗಿ ಹರಡುತ್ತದೆ.",
        "prevention_en": "Improve air circulation via staking and spacing, avoid wet foliage overnight, and remove volunteer solanaceous plants.",
        "prevention_kn": "ಸಸಿಗಳಿಗೆ ಆಧಾರ ನೀಡಿ ಗಾಳಿಯಾಡುವಂತೆ ಮಾಡಿ, ರಾತ್ರಿ ಎಲೆಗಳು ಒದ್ದೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
        "treatment_en": "Isolate or destroy severely blighted plants immediately to protect neighboring crops; seek urgent KVK guidance for approved protective sprays.",
        "treatment_kn": "ತೀವ್ರವಾಗಿ ಬಾಧಿತ ಸಸಿಗಳನ್ನು ತಕ್ಷಣ ಬೇರ್ಪಡಿಸಿ ಮತ್ತು ಅನುಮೋದಿತ ಸಿಂಪಡಣೆಗಾಗಿ ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    },
    "Potato___Early_blight": {
        "crop_en": "Potato",
        "crop_kn": "ಆಲೂಗಡ್ಡೆ",
        "disease_en": "Early Blight (Alternaria solani)",
        "disease_kn": "ಆಲೂಗಡ್ಡೆ ಆರಂಭಿಕ ಅಂಗಮಾರಿ",
        "symptoms_en": "Small dark brown lesions with concentric rings on older leaves, leading to premature defoliation.",
        "symptoms_kn": "ಹಳೆಯ ಎಲೆಗಳ ಮೇಲೆ ವೃತ್ತಾಕಾರದ ಗಾಢ ಕಂದು ಕಲೆಗಳು ಕಾಣಿಸಿಕೊಂಡು ಎಲೆಗಳು ಉದುರುತ್ತವೆ.",
        "causes_en": "Alternaria solani fungus surviving in crop debris and spreading via wind and rain splash.",
        "causes_kn": "ಬೆಳೆ ಅವಶೇಷಗಳಲ್ಲಿ ಉಳಿಯುವ ಶಿಲೀಂಧ್ರವು ಗಾಳಿ ಮತ್ತು ಮಳೆಯ ಹನಿಗಳಿಂದ ಹರಡುತ್ತದೆ.",
        "prevention_en": "Rotate with non-host crops (cereals/pulses), maintain balanced NPK nutrition, and clear post-harvest debris.",
        "prevention_kn": "ಧಾನ್ಯ ಅಥವಾ ದ್ವಿದಳ ಧಾನ್ಯಗಳೊಂದಿಗೆ ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ ಮತ್ತು ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ನೀಡಿ.",
        "treatment_en": "Remove infected lower foliage and consult local agronomy extension services for region-approved fungicide schedules.",
        "treatment_kn": "ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದು ಸ್ಥಳೀಯ ಕೃಷಿ ವಿಸ್ತರಣಾ ಅಧಿಕಾರಿಗಳ ಸಲಹೆಯಂತೆ ಕ್ರಮ ಕೈಗೊಳ್ಳಿ.",
    },
    "Potato___Late_blight": {
        "crop_en": "Potato",
        "crop_kn": "ಆಲೂಗಡ್ಡೆ",
        "disease_en": "Late Blight (Phytophthora infestans)",
        "disease_kn": "ಆಲೂಗಡ್ಡೆ ತಡವಾದ ಅಂಗಮಾರಿ",
        "symptoms_en": "Dark water-soaked lesions at leaf tips/margins that turn necrotic and spread rapidly; tubers may show brown dry rot.",
        "symptoms_kn": "ಎಲೆಗಳ ತುದಿಯಲ್ಲಿ ನೀರಿನಿಂದ ನೆನೆದ ಕಪ್ಪು ಕಲೆಗಳು ವೇಗವಾಗಿ ಹರಡುತ್ತವೆ; ಗಡ್ಡೆಗಳೂ ಕೊಳೆಯಬಹುದು.",
        "causes_en": "Cool, humid conditions (>80% RH) with overcast skies favor rapid sporangia spread.",
        "causes_kn": "ಹೆಚ್ಚಿನ ತೇವಾಂಶ (>80%) ಮತ್ತು ಮೋಡಕವಿದ ತಂಪು ಹವಾಮಾನದಲ್ಲಿ ವೇಗವಾಗಿ ಹರಡುತ್ತದೆ.",
        "prevention_en": "Plant certified blight-free seed tubers, hill soil well over tubers, and monitor forecasts during wet spells.",
        "prevention_kn": "ಪ್ರಮಾಣೀಕೃತ ರೋಗಮುಕ್ತ ಬೀಜದ ಗಡ್ಡೆಗಳನ್ನು ನೆಡಿ ಮತ್ತು ಮಣ್ಣನ್ನು ಚೆನ್ನಾಗಿ ಏರಿಸಿ.",
        "treatment_en": "Destroy infected haulms before harvest to protect tubers and consult KVK for approved management protocols.",
        "treatment_kn": "ಕೊಯ್ಲಿಗೆ ಮುನ್ನ ಸೋಂಕಿತ ಕಾಂಡಗಳನ್ನು ನಾಶಪಡಿಸಿ ಮತ್ತು KVK ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ.",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "crop_en": "Maize (Corn)",
        "crop_kn": "ಮೆಕ್ಕೆಜೋಳ",
        "disease_en": "Northern Corn Leaf Blight",
        "disease_kn": "ಮೆಕ್ಕೆಜೋಳದ ಎಲೆ ಅಂಗಮಾರಿ ರೋಗ",
        "symptoms_en": "Long, elliptical, grayish-green to tan 'cigar-shaped' lesions (2.5–15 cm) parallel to leaf veins.",
        "symptoms_kn": "ಎಲೆಗಳ ನರಗಳಿಗೆ ಸಮಾನಾಂತರವಾಗಿ ಉದ್ದನೆಯ ಬೂದು-ಹಸಿರು ಅಥವಾ ಕಂದು ಬಣ್ಣದ ಕಲೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
        "causes_en": "Fungus Exserohilum turcicum favored by moderate temperatures (18-27°C) and heavy dew.",
        "causes_kn": "ಮಧ್ಯಮ ತಾಪಮಾನ ಮತ್ತು ಹೆಚ್ಚಿನ ಇಬ್ಬನಿ/ತೇವಾಂಶದಲ್ಲಿ ಎಕ್ಸೆರೋಹಿಲಮ್ ಟರ್ಸಿಕಮ್ ಶಿಲೀಂಧ್ರದಿಂದ ಬರುತ್ತದೆ.",
        "prevention_en": "Grow tolerant hybrids suited to Karnataka Kharif/Rabi zones, rotate crops, and plow under infected residue.",
        "prevention_kn": "ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬೆಳೆಯಿರಿ, ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ ಮತ್ತು ಬೆಳೆ ಅವಶೇಷಗಳನ್ನು ಮಣ್ಣಿನಲ್ಲಿ ಸೇರಿಸಿ.",
        "treatment_en": "Scout before tasseling; if threshold is exceeded, consult your local agriculture department for approved foliar sprays.",
        "treatment_kn": "ತೆನೆ ಬರುವ ಮುನ್ನ ಪರಿಶೀಲಿಸಿ; ತೀವ್ರವಾಗಿದ್ದರೆ ಕೃಷಿ ಇಲಾಖೆಯ ಸಲಹೆಯಂತೆ ಸಿಂಪಡಣೆ ಮಾಡಿ.",
    },
    "Corn_(maize)___Common_rust_": {
        "crop_en": "Maize (Corn)",
        "crop_kn": "ಮೆಕ್ಕೆಜೋಳ",
        "disease_en": "Common Rust (Puccinia sorghi)",
        "disease_kn": "ಮೆಕ್ಕೆಜೋಳದ ತುಕ್ಕು ರೋಗ",
        "symptoms_en": "Small, elongated cinnamon-brown powdery pustules scattered on both upper and lower leaf surfaces.",
        "symptoms_kn": "ಎಲೆಯ ಮೇಲ್ಭಾಗ ಮತ್ತು ಕೆಳಭಾಗದಲ್ಲಿ ಸಣ್ಣ ದಾಲ್ಚಿನ್ನಿ-ಕಂದು ಬಣ್ಣದ ಪುಡಿಯಂತಹ ಗುಳ್ಳೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
        "causes_en": "Airborne Puccinia sorghi urediniospores thriving in cool, moist conditions.",
        "causes_kn": "ತಂಪು ಮತ್ತು ತೇವಾಂಶದ ವಾತಾವರಣದಲ್ಲಿ ಗಾಳಿಯ ಮೂಲಕ ಹರಡುವ ಶಿಲೀಂಧ್ರ.",
        "prevention_en": "Select rust-resistant maize hybrids and avoid late planting in high-humidity pockets.",
        "prevention_kn": "ತುಕ್ಕು ರೋಗ ನಿರೋಧಕ ಮೆಕ್ಕೆಜೋಳದ ತಳಿಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡಿ.",
        "treatment_en": "Mild infections rarely require chemical control; consult local extension specialists if pustules cover >20% leaf area.",
        "treatment_kn": "ಸೌಮ್ಯ ಸೋಂಕಿಗೆ ಔಷಧಿ ಅಗತ್ಯವಿರುವುದಿಲ್ಲ; ಹೆಚ್ಚಾದರೆ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    },
}

CROP_REFERENCE_PROFILES = {
    "rice": {"N": (60, 120), "P": (30, 60), "K": (30, 60), "temp": (20, 35), "humidity": (65, 95), "ph": (5.0, 7.5), "rainfall": (120, 300), "kn": "ಭತ್ತ (Rice)", "season": "Kharif / Summer"},
    "maize": {"N": (60, 120), "P": (30, 65), "K": (20, 55), "temp": (18, 32), "humidity": (50, 80), "ph": (5.5, 7.5), "rainfall": (50, 130), "kn": "ಮೆಕ್ಕೆಜೋಳ (Maize)", "season": "Kharif / Rabi"},
    "chickpea": {"N": (15, 50), "P": (40, 80), "K": (20, 50), "temp": (15, 28), "humidity": (20, 60), "ph": (6.0, 8.0), "rainfall": (30, 80), "kn": "ಕಡಲೆ (Chickpea)", "season": "Rabi"},
    "pigeonpeas": {"N": (15, 45), "P": (40, 80), "K": (20, 50), "temp": (20, 35), "humidity": (40, 75), "ph": (5.5, 7.8), "rainfall": (60, 140), "kn": "ತೊಗರಿ (Pigeonpea / Tur)", "season": "Kharif"},
    "cotton": {"N": (80, 140), "P": (35, 65), "K": (35, 70), "temp": (22, 36), "humidity": (45, 75), "ph": (6.0, 8.2), "rainfall": (50, 110), "kn": "ಹತ್ತಿ (Cotton)", "season": "Kharif"},
    "groundnut": {"N": (15, 45), "P": (35, 70), "K": (25, 55), "temp": (22, 34), "humidity": (45, 75), "ph": (5.8, 7.5), "rainfall": (50, 110), "kn": "ಶೇಂಗಾ / ನೆಲಗಡಲೆ (Groundnut)", "season": "Kharif / Rabi"},
    "ragi": {"N": (30, 70), "P": (20, 45), "K": (20, 45), "temp": (20, 32), "humidity": (45, 80), "ph": (5.0, 7.5), "rainfall": (45, 110), "kn": "ರಾಗಿ (Finger Millet)", "season": "Kharif"},
    "sugarcane": {"N": (100, 180), "P": (45, 85), "K": (50, 100), "temp": (22, 36), "humidity": (55, 85), "ph": (6.0, 7.8), "rainfall": (100, 220), "kn": "ಕಬ್ಬು (Sugarcane)", "season": "Annual"},
    "banana": {"N": (80, 140), "P": (40, 80), "K": (80, 140), "temp": (22, 35), "humidity": (65, 90), "ph": (5.8, 7.5), "rainfall": (100, 200), "kn": "ಬಾಳೆ (Banana)", "season": "Perennial"},
    "tomato": {"N": (60, 110), "P": (40, 75), "K": (40, 80), "temp": (18, 30), "humidity": (50, 80), "ph": (5.8, 7.2), "rainfall": (40, 100), "kn": "ಟೊಮೆಟೊ (Tomato)", "season": "All Seasons"},
}

ASSISTANT_KB = [
    {
        "id": "soil_npk_basics",
        "tags": ["soil", "npk", "nitrogen", "phosphorus", "potassium", "ph", "fertilizer", "ಮಣ್ಣು", "ರಸಗೊಬ್ಬರ", "ಪೋಷಕಾಂಶ"],
        "title_en": "Interpreting Soil NPK and pH",
        "title_kn": "ಮಣ್ಣಿನ NPK ಮತ್ತು pH ಅರ್ಥೈಸುವುದು",
        "answer_en": (
            "Verified agronomic principle: Soil pH between 6.0 and 7.5 maximizes nutrient availability for most Karnataka field crops. "
            "Acidic soils (pH < 5.5) often benefit from agricultural lime, while alkaline/sodic soils (pH > 8.2) may need gypsum and organic matter. "
            "Note: NPK values alone do not capture micronutrients (Zinc, Boron, Iron) or soil organic carbon—use a full Soil Health Card lab test every 2–3 years."
        ),
        "answer_kn": (
            "ದೃಢೀಕೃತ ಕೃಷಿ ಮಾಹಿತಿ: ಹೆಚ್ಚಿನ ಬೆಳೆಗಳಿಗೆ ಮಣ್ಣಿನ pH 6.0 ರಿಂದ 7.5 ರ ನಡುವೆ ಇದ್ದರೆ ಪೋಷಕಾಂಶಗಳು ಉತ್ತಮವಾಗಿ ಲಭ್ಯವಾಗುತ್ತವೆ. "
            "ಆಮ್ಲೀಯ ಮಣ್ಣಿಗೆ (pH < 5.5) ಕೃಷಿ ಸುಣ್ಣ ಮತ್ತು ಕ್ಷಾರೀಯ ಮಣ್ಣಿಗೆ (pH > 8.2) ಜಿಪ್ಸಮ್ ಹಾಗೂ ಸಾವಯವ ಗೊಬ್ಬರ ಉಪಯುಕ್ತ. "
            "ಗಮನಿಸಿ: ಕೇವಲ NPK ಪರೀಕ್ಷೆಯಿಂದ ಸತು, ಬೋರಾನ್ ಮುಂತಾದ ಲಘು ಪೋಷಕಾಂಶಗಳ ಸ್ಥಿತಿ ತಿಳಿಯುವುದಿಲ್ಲ; ಸಂಪೂರ್ಣ ಮಣ್ಣು ಆರೋಗ್ಯ ಚೀಟಿ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ."
        ),
    },
    {
        "id": "irrigation_timing",
        "tags": ["irrigation", "water", "drip", "moisture", "rain", "ನೀರಾವರಿ", "ನೀರು", "ಹನಿ ನೀರಾವರಿ"],
        "title_en": "Smart Irrigation & Critical Growth Stages",
        "title_kn": "ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ ಮತ್ತು ಬೆಳೆಯ ಪ್ರಮುಖ ಹಂತಗಳು",
        "answer_en": (
            "Verified practice: Water demand peaks during flowering and grain-filling/fruit-setting stages (higher Kc coefficient). "
            "Drip irrigation typically improves water-use efficiency compared to flood irrigation and reduces foliar fungal diseases. "
            "Always adjust irrigation after rainfall (>10 mm effective rain) and irrigate early morning or late evening to minimize evaporation."
        ),
        "answer_kn": (
            "ದೃಢೀಕೃತ ಪದ್ಧತಿ: ಹೂ ಬಿಡುವ ಮತ್ತು ಕಾಳು/ಕಾಯಿ ಕಟ್ಟುವ ಹಂತಗಳಲ್ಲಿ ಬೆಳೆಗೆ ನೀರಿನ ಅವಶ್ಯಕತೆ ಅತಿ ಹೆಚ್ಚು. "
            "ಹನಿ ನೀರಾವರಿಯಿಂದ ನೀರಿನ ಉಳಿತಾಯವಾಗುವುದಲ್ಲದೆ ಎಲೆಗಳ ಶಿಲೀಂಧ್ರ ರೋಗಗಳೂ ಕಡಿಮೆಯಾಗುತ್ತವೆ. "
            "10 ಮಿ.ಮೀ ಗಿಂತ ಹೆಚ್ಚು ಮಳೆಯಾದಾಗ ನೀರಾವರಿಯನ್ನು ಮುಂದೂಡಿ ಮತ್ತು ಆವಿಯಾಗುವುದನ್ನು ತಪ್ಪಿಸಲು ಬೆಳಿಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ನೀರು ಹಾಯಿಸಿ."
        ),
    },
    {
        "id": "blight_management",
        "tags": ["blight", "tomato", "potato", "disease", "fungus", "leaf", "spot", "ರೋಗ", "ಅಂಗಮಾರಿ", "ಟೊಮೆಟೊ", "ಎಲೆ"],
        "title_en": "Managing Early & Late Blight in Tomato/Potato",
        "title_kn": "ಟೊಮೆಟೊ ಮತ್ತು ಆಲೂಗಡ್ಡೆ ಅಂಗಮಾರಿ ರೋಗ ನಿರ್ವಹಣೆ",
        "answer_en": (
            "Verified disease management: Early blight causes concentric target-like brown spots on older leaves, whereas late blight causes rapid water-soaked lesions in cool, humid weather. "
            "Prevent spread by avoiding overhead irrigation, spacing plants for airflow, removing infected lower leaves, and consulting your local Krishi Vigyan Kendra (KVK) before choosing any fungicide."
        ),
        "answer_kn": (
            "ರೋಗ ನಿರ್ವಹಣೆ: ಆರಂಭಿಕ ಅಂಗಮಾರಿಯಲ್ಲಿ ಹಳೆಯ ಎಲೆಗಳ ಮೇಲೆ ವೃತ್ತಾಕಾರದ ಕಂದು ಕಲೆಗಳು ಬರುತ್ತವೆ; ತಡವಾದ ಅಂಗಮಾರಿಯು ತಂಪು-ತೇವ ಹವಾಮಾನದಲ್ಲಿ ವೇಗವಾಗಿ ಹರಡುತ್ತದೆ. "
            "ಮೇಲಿನಿಂದ ನೀರು ಸಿಂಪಡಿಸಬೇಡಿ, ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ ಮತ್ತು ಶಿಲೀಂಧ್ರನಾಶಕ ಬಳಸುವ ಮುನ್ನ ಸ್ಥಳೀಯ KVK ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ."
        ),
    },
    {
        "id": "karnataka_kharif_rabi",
        "tags": ["karnataka", "davangere", "kharif", "rabi", "maize", "ragi", "cotton", "tur", "ಕರ್ನಾಟಕ", "ದಾವಣಗೆರೆ", "ಮುಂಗಾರು", "ಹಿಂಗಾರು"],
        "title_en": "Karnataka Cropping Seasons (Kharif & Rabi)",
        "title_kn": "ಕರ್ನಾಟಕದ ಮುಂಗಾರು ಮತ್ತು ಹಿಂಗಾರು ಬೆಳೆ ಪದ್ಧತಿ",
        "answer_en": (
            "Regional agronomy reference: In central Karnataka (including Davangere, Haveri, Chitradurga), major Kharif (June–October) crops include Maize, Cotton, Pigeonpea (Tur), Groundnut, Ragi, and Paddy (under canal/borewell irrigation). "
            "Major Rabi (October–February) crops include Chickpea (Bengal gram), Jowar (Sorghum), Sunflower, and Maize. Check soil moisture and IMD/Open-Meteo forecasts before sowing."
        ),
        "answer_kn": (
            "ಪ್ರಾದೇಶಿಕ ಕೃಷಿ ಮಾಹಿತಿ: ಮಧ್ಯ ಕರ್ನಾಟಕದಲ್ಲಿ (ದಾವಣಗೆರೆ, ಹಾವೇರಿ, ಚಿತ್ರದುರ್ಗ) ಮುಂಗಾರು (ಜೂನ್–ಅಕ್ಟೋಬರ್) ಪ್ರಮುಖ ಬೆಳೆಗಳು ಮೆಕ್ಕೆಜೋಳ, ಹತ್ತಿ, ತೊಗರಿ, ಶೇಂಗಾ, ರಾಗಿ ಮತ್ತು ಭತ್ತ. "
            "ಹಿಂಗಾರು (ಅಕ್ಟೋಬರ್–ಫೆಬ್ರವರಿ) ಬೆಳೆಗಳಾಗಿ ಕಡಲೆ, ಜೋಳ ಮತ್ತು ಸೂರ್ಯಕಾಂತಿ ಬೆಳೆಯಲಾಗುತ್ತದೆ. ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಮಳೆ ಮುನ್ಸೂಚನೆ ಪರಿಶೀಲಿಸಿ."
        ),
    },
    {
        "id": "weather_spray_decision",
        "tags": ["weather", "rain", "wind", "spray", "harvest", "ಹವಾಮಾನ", "ಮಳೆ", "ಗಾಳಿ", "ಸಿಂಪಡಣೆ"],
        "title_en": "Weather-Based Spraying & Harvesting Decisions",
        "title_kn": "ಹವಾಮಾನ ಆಧಾರಿತ ಸಿಂಪಡಣೆ ಮತ್ತು ಕೊಯ್ಲು ನಿರ್ಧಾರಗಳು",
        "answer_en": (
            "Practical rule of thumb: Avoid foliar spraying if rain is expected within 4–6 hours or if wind speed exceeds 15 km/h (causes drift and waste). "
            "Schedule harvesting during dry spells when relative humidity is lower to prevent post-harvest fungal spoilage in grains."
        ),
        "answer_kn": (
            "ಪ್ರಾಯೋಗಿಕ ನಿಯಮ: ಮುಂದಿನ 4–6 ಗಂಟೆಗಳಲ್ಲಿ ಮಳೆ ಬರುವ ಸಾಧ್ಯತೆ ಇದ್ದರೆ ಅಥವಾ ಗಾಳಿಯ ವೇಗ 15 ಕಿ.ಮೀ/ಗಂಟೆಗಿಂತ ಹೆಚ್ಚಿದ್ದರೆ ಎಲೆ ಸಿಂಪಡಣೆ ಮಾಡಬೇಡಿ. "
            "ಧಾನ್ಯಗಳು ಹಾಳಾಗದಂತೆ ತಡೆಯಲು ಒಣ ಹವಾಮಾನದಲ್ಲಿ ಕೊಯ್ಲು ಮಾಡಿ."
        ),
    },
]
