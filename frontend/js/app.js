import { apiRequest, getStoredUser, getToken, setStoredUser, setToken } from "./api.js";
import { renderBarChart, renderTempForecastChart } from "./charts.js";
import { getLang, setLang,t } from "./i18n.js";

const appEl = document.getElementById("app");
const esc = (s) => String(s ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const isAuthed = () => Boolean(getToken() && getStoredUser());

function getAiTools() {
  return [
  { id: "disease", icon: "🌿", title: t("toolDisease"), desc: t("descDisease") },
  { id: "crop", icon: "🌾", title: t("toolCrop"), desc: t("descCrop") },
  { id: "weather", icon: "⛅", title: t("toolWeather"), desc: t("descWeather") },
  { id: "soil", icon: "🧪", title: t("toolSoil"), desc: t("descSoil") },
  { id: "assistant", icon: "🤖", title: t("toolAssistant"), desc: t("descAssistant") },
  { id: "irrigation", icon: "💧", title: t("toolIrrigation"), desc: t("descIrrigation") },
  { id: "yield", icon: "📈", title: t("toolYield"), desc: t("descYield") },
  { id: "market", icon: "💰", title: t("toolMarket"), desc: t("descMarket") },
  { id: "farms", icon: "📋", title: t("toolFarms"), desc: t("descFarms") },
  { id: "profit", icon: "💵", title: t("toolProfit"), desc: t("descProfit") },
  { id: "pest", icon: "🐛", title: t("toolPest"), desc: t("descPest") },
  { id: "weed", icon: "🌱", title: t("toolWeed"), desc: t("descWeed") },
  { id: "history", icon: "🕒", title: t("toolHistory"), desc: t("descHistory") },
  { id: "profile", icon: "⚙️", title: t("toolProfile"), desc: t("descProfile") },
  { id: "dashboard", icon: "🚜", title: t("toolDashboard"), desc: t("descDashboard") },
];
}
function renderPage() {
  const user = getStoredUser();
  const langLabel = {
  en: "ಕನ್ನಡ",
  kn: "हिन्दी",
  hi: "English"
}[getLang()];

  appEl.innerHTML = `
    <header class="navbar">
      <div class="logo">Agri by <span>tech-AI</span></div>
      <nav>
        <a href="#home">${t("home")}</a>
<a href="#tools">${t("aiTools")}</a>
<a href="#about">${t("about")}</a>
        <button class="nav-pill" id="langBtn">${langLabel}</button>
        ${user
          ? `<button class="nav-pill" id="profileBtn">${esc(user.full_name)}</button><button class="nav-btn" id="logoutBtn">Sign Out</button>`
          : `<button class="nav-btn" id="authBtn">Sign In / Register</button>`}
      </nav>
    </header>

    <section class="hero" id="home">
      <div class="hero-content">
        <div class="badge">🌐 ${t("heroBadge")}</div>
        <h1>${t("Smart Farming")}<br><span>${t("With Artificial Intelligence")}</span></h1>
        <p>${t("Empowering Farmers with AI Technology.Discover smart solutions for crop health, farming recommendations, live weather, mandi prices, and modern agriculture.")}</p>
        <a href="#tools" class="explore-btn">${t("explore")} →</a>
      </div>
      <div class="hero-image" aria-hidden="true">
        <div class="big-icon">🚜</div>
        <div class="floating-icon icon1">🤖</div>
        <div class="floating-icon icon2">🐄</div>
        <div class="floating-icon icon3">💧</div>
        <div class="floating-icon icon4">🧑‍🌾</div>
        <div class="floating-icon icon5">🌱</div>
        <div class="floating-icon icon6">🌾</div>
      </div>
    </section>

    <section class="tools-section" id="tools">
      <div class="section-heading">
        <span>${t("heroBadge")}</span>
<h2>${t("toolsHeading")}</h2>
<p>${t("toolsDescription")}</p>
      </div>
      <div class="tools-container">
        ${getAiTools().map((tool) => `
          <div class="tool-card">
            <div class="tool-icon">${tool.icon}</div>
            <h3>${esc(tool.title)}</h3>
            <p>${esc(tool.desc)}</p>
            <button data-open-tool="${tool.id}">Open Tool →</button>
          </div>
        `).join("")}
      </div>
    </section>

    <section class="about-section" id="about">
      <h2>About Agri by tech-AI</h2>
      <p>Built for Indian farmers, students, and agricultural researchers in English and Kannada. Powered by real ML model integration, Indian Soil Health Card standards, Open-Meteo weather, FAO-56 irrigation math, and Government of India AGMARKNET data.</p>
    </section>

    <footer>© 2026 Agri by tech-AI — Smart Agriculture Platform</footer>

    <div class="tool-modal" id="toolModal">
      <div class="modal-content">
        <button class="close-btn" id="closeModal" aria-label="Close">×</button>
        <div id="modalBody"></div>
      </div>
    </div>
  `;
  document.getElementById("langBtn").addEventListener("click", () => {
  const current = getLang();
  const next = current === "en" ? "kn" : current === "kn" ? "hi" : "en";
  setLang(next);
  renderPage();
});
  document.getElementById("authBtn")?.addEventListener("click", () => openModal("auth"));
  document.getElementById("profileBtn")?.addEventListener("click", () => openModal("profile"));
  document.getElementById("logoutBtn")?.addEventListener("click", () => { setToken(""); setStoredUser(null); renderPage(); });
  document.getElementById("closeModal").addEventListener("click", closeModal);
  document.getElementById("toolModal").addEventListener("click", (e) => { if (e.target.id === "toolModal") closeModal(); });
  document.querySelectorAll("[data-open-tool]").forEach((btn) => btn.addEventListener("click", () => openModal(btn.dataset.openTool)));
}

function closeModal() { document.getElementById("toolModal").style.display = "none"; }

function openModal(toolId) {
  console.log("OPEN TOOL CLICKED:", toolId);
  const modal = document.getElementById("toolModal");
  const body = document.getElementById("modalBody");
  modal.style.display = "flex";
  if (toolId !== "auth" && !isAuthed()) return renderAuthModal(body, toolId);

  switch (toolId) {
    case "auth": return renderAuthModal(body, null);
    case "disease": return renderDiseaseModal(body);
    case "crop": return renderCropModal(body);
    case "weather": return renderWeatherModal(body);
    case "soil": return renderSoilModal(body);
    case "assistant": return renderAssistantModal(body);
    case "irrigation": return renderIrrigationModal(body);
    case "yield": return renderYieldModal(body);
    case "market": return renderMarketModal(body);
    case "farms": return renderFarmsModal(body);
    case "profit": return renderProfitModal(body);
    case "history": return renderHistoryModal(body);
    case "profile": return renderProfileModal(body);
    case "dashboard": return renderDashboardModal(body);
    
    case "pest":
    case "weed":
      return renderPestWeedModal(body, toolId);
  }
}




function renderPestWeedModal(el, detectionType) {
  const isPest = detectionType === "pest";

  el.innerHTML = `
    <style>
      .pest-dashboard {
        color: #eafff3;
        font-family: inherit;
      }

      .pest-hero {
        position: relative;
        padding: 25px 20px;
        text-align: center;
        border-radius: 20px;
        background: linear-gradient(135deg, #063c2b, #08784d);
        border: 1px solid rgba(50,255,160,.3);
        box-shadow: 0 0 25px rgba(0,255,130,.12);
      }

      .pest-hero-icon {
        font-size: 48px;
        margin-bottom: 10px;
      }

      .pest-eyebrow {
        color: #63eaa5;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
      }

      .pest-hero h2 {
        color: #62ffb0;
        font-size: 26px;
        margin: 10px 0;
      }

      .pest-hero p {
        color: #d1f7e2;
        font-size: 14px;
        margin: 0;
      }

      .pest-info {
        margin: 18px 0;
        padding: 14px;
        border-radius: 12px;
        background: rgba(20,190,110,.09);
        border: 1px solid rgba(50,255,160,.2);
        text-align: center;
        color: #8fffc1;
        font-size: 13px;
      }

      .pest-upload-box {
        display: block;
        padding: 28px 15px;
        margin-top: 18px;
        text-align: center;
        border: 2px dashed #28db91;
        border-radius: 18px;
        background: rgba(15,110,70,.12);
        cursor: pointer;
        transition: .25s ease;
      }

      .pest-upload-box:hover {
        background: rgba(20,200,120,.15);
        border-color: #70ffb6;
        transform: translateY(-2px);
      }

      .pest-upload-icon {
        font-size: 42px;
        margin-bottom: 10px;
      }

      .pest-upload-box strong {
        display: block;
        color: #70ffb6;
        font-size: 15px;
        margin-bottom: 8px;
      }

      .pest-upload-box small {
        color: #a9cbb8;
        font-size: 12px;
      }

      .pest-preview-wrap {
        display: none;
        margin-top: 18px;
        padding: 12px;
        background: rgba(10,50,35,.8);
        border: 1px solid rgba(50,255,150,.25);
        border-radius: 16px;
        text-align: center;
      }

      .pest-preview-wrap img {
        max-width: 100%;
        max-height: 280px;
        object-fit: contain;
        border-radius: 12px;
      }

      .pest-analyze-btn {
        width: 100%;
        margin-top: 18px;
        padding: 15px;
        border: none;
        border-radius: 12px;
        background: linear-gradient(135deg,#08c982,#00e6a0);
        color: #003d29;
        font-size: 15px;
        font-weight: 800;
        cursor: pointer;
        transition: .25s;
      }

      .pest-analyze-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(0,255,145,.2);
      }

      .pest-analyze-btn:disabled {
        opacity: .6;
        cursor: not-allowed;
        transform: none;
      }

      .pest-result-box {
        margin-top: 20px;
        padding: 18px;
        border-radius: 16px;
        background: rgba(5,45,30,.85);
        border: 1px solid rgba(50,255,150,.25);
      }

      .pest-result-card {
        margin-top: 12px;
        padding: 16px;
        border-radius: 12px;
        background: linear-gradient(135deg,#104b34,#0b3528);
        border: 1px solid rgba(70,255,160,.2);
      }

      .pest-result-card h4 {
        color: #75ffb7;
        margin: 0 0 12px;
        font-size: 16px;
      }

      .pest-confidence {
        color: #fff;
        font-size: 14px;
      }

      .pest-progress {
        height: 9px;
        margin-top: 10px;
        background: #163b2d;
        border-radius: 20px;
        overflow: hidden;
      }

      .pest-progress span {
        display: block;
        height: 100%;
        background: linear-gradient(90deg,#09c879,#6affb4);
        border-radius: 20px;
      }

      .pest-loading {
        padding: 25px 10px;
        text-align: center;
        color: #7affb8;
      }

      .pest-spinner {
        width: 38px;
        height: 38px;
        margin: 0 auto 15px;
        border: 4px solid #164b34;
        border-top-color: #36f6a0;
        border-radius: 50%;
        animation: pestSpin .8s linear infinite;
      }

      @keyframes pestSpin {
        to { transform: rotate(360deg); }
      }

      .pest-note {
        margin-top: 15px;
        color: #a8cbb7;
        font-size: 12px;
        line-height: 1.6;
      }

      .pest-alert {
        padding: 15px;
        border-radius: 12px;
        background: rgba(180,130,20,.12);
        border: 1px solid rgba(255,190,50,.35);
        color: #ffe3a0;
      }

      @media(max-width:480px) {
        .pest-hero h2 { font-size: 21px; }
        .pest-hero { padding: 20px 12px; }
      }
    </style>

    <div class="pest-dashboard">

      <div class="pest-hero">
        <div class="pest-hero-icon">
          ${isPest ? "🐛" : "🌱"}
        </div>

        <span class="pest-eyebrow">
          AGRI BY TECH-AI • SMART FARMING
        </span>

        <h2>
          ${isPest ? "AI Pest Detection" : "AI Weed Detection"}
        </h2>

        <p>
          ${isPest
            ? "Identify crop pests using advanced YOLO11 AI technology."
            : "Upload a crop image for weed detection."}
        </p>
      </div>

      <div class="pest-info">
        ${isPest
          ? "🤖 YOLO11 AI Detection Engine • Image Analysis"
          : "🌱 Weed detection model is not yet integrated."}
      </div>

      <form id="pestWeedForm">

        <label class="pest-upload-box" for="pestWeedFile">
          <div class="pest-upload-icon">📸</div>
          <strong>Choose or Capture Crop Image</strong>
          <small>Click here to upload your crop photograph</small>
          <small style="display:block;margin-top:8px;">
            JPG • PNG • WEBP | Maximum 5 MB
          </small>

          <input
            type="file"
            id="pestWeedFile"
            accept="image/jpeg,image/png,image/webp"
            capture="environment"
            hidden
            required
          />
        </label>

        <div class="pest-preview-wrap" id="pestPreviewWrap">
          <p style="color:#76ffb7;font-weight:700;">
            🌿 Selected Crop Image
          </p>
          <img id="pestWeedPreview" alt="Crop image preview" />
        </div>

        <button type="submit"
          class="pest-analyze-btn"
          id="pestAnalyzeBtn">
          🔍 Analyze Crop Image →
        </button>

      </form>

      <div id="pestWeedResult" style="display:none;"></div>

      <p class="pest-note">
        🛡️ AI-powered agricultural assistance.
        For accurate pest identification, upload a clear,
        close-up photograph of the affected crop.
      </p>

    </div>
  `;

  const form = el.querySelector("#pestWeedForm");
  const fileInput = el.querySelector("#pestWeedFile");
  const preview = el.querySelector("#pestWeedPreview");
  const previewWrap = el.querySelector("#pestPreviewWrap");
  const result = el.querySelector("#pestWeedResult");
  const analyzeBtn = el.querySelector("#pestAnalyzeBtn");

  let previewURL = null;

  const showMessage = (message) => {
    result.style.display = "block";
    result.innerHTML = `
      <div class="pest-alert">${message}</div>
    `;
  };

  fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];

    result.style.display = "none";

    if (previewURL) {
      URL.revokeObjectURL(previewURL);
      previewURL = null;
    }

    previewWrap.style.display = "none";

    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      fileInput.value = "";
      showMessage("⚠️ Please upload JPG, PNG or WEBP images only.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      fileInput.value = "";
      showMessage("⚠️ Image size must be below 5 MB.");
      return;
    }

    previewURL = URL.createObjectURL(file);
    preview.src = previewURL;
    previewWrap.style.display = "block";
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const file = fileInput.files[0];

    if (!file) {
      showMessage("⚠️ Please select a crop image first.");
      return;
    }

    if (!isPest) {
      showMessage("🌱 Weed detection model is not integrated yet.");
      return;
    }

    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "⏳ AI Analyzing Image...";

    result.style.display = "block";
    result.innerHTML = `
      <div class="pest-result-box pest-loading">
        <div class="pest-spinner"></div>
        <h3>AI is analyzing your crop...</h3>
        <p>YOLO11 is processing the uploaded image.</p>
        <small>Please wait...</small>
      </div>
    `;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("detection_type", "pest");

    try {
      const data = await apiRequest(
        "/api/pest-weed/analyze",
        {
          method: "POST",
          body: formData
        }
      );

      const detections = Array.isArray(data.detections)
        ? data.detections
        : [];

      if (detections.length === 0) {
        result.innerHTML = `
          <div class="pest-result-box">
            <h3>🔍 No Pests Detected</h3>
            <p>${esc(data.message || "Try uploading a clearer crop image.")}</p>
            <p class="pest-note">
              Make sure the affected plant area is clearly visible.
            </p>
          </div>
        `;
        return;
      }

      result.innerHTML = `
        <div class="pest-result-box">

          <span class="pest-eyebrow">AI ANALYSIS COMPLETED</span>

          <h3 style="color:#70ffb6;margin-top:10px;">
            🐛 Pest Detection Results
          </h3>

          <p>${esc(data.message || "Detection completed successfully.")}</p>

          <div style="
            margin:15px 0;
            padding:12px;
            border-radius:10px;
            background:rgba(20,190,110,.12);
            color:#80ffbb;">
            ✅ ${detections.length} detection(s) found
          </div>

          ${detections.map((item, index) => {
            const confidence = Number(item.confidence);
            const validConfidence = Number.isFinite(confidence)
              ? Math.max(0, Math.min(100, confidence))
              : 0;

            return `
              <div class="pest-result-card">

                <h4>
                  🐛 ${index + 1}. ${esc(item.pest || "Unknown Pest")}
                </h4>

                <div class="pest-confidence">
                  <strong>AI Confidence:</strong>
                  ${validConfidence.toFixed(2)}%
                </div>

                <div class="pest-progress">
                  <span style="width:${validConfidence}%;"></span>
                </div>

              </div>
            `;
          }).join("")}

          <p class="pest-note">
            ⚠️ AI predictions are estimates. Verify the pest
            identification before applying pesticides or treatments.
          </p>

        </div>
      `;

    } catch (error) {
      result.innerHTML = `
        <div class="pest-alert">
          <h3>⚠️ Analysis Failed</h3>
          <p>${esc(error.message || "Unable to analyze image. Please try again.")}</p>
        </div>
      `;

    } finally {
      analyzeBtn.disabled = false;
      analyzeBtn.textContent = "🔍 Analyze Crop Image →";
    }
  });
}


function renderAuthModal(el, nextTool) {
  let mode = "login";
  const draw = () => {
    const isReg = mode === "register";
    el.innerHTML = `
      <h2>${isReg ? "Create Farmer Account" : "Farmer Sign In"}</h2>
      <div id="authErr" style="margin-top:12px;"></div>
      <form id="authForm" class="crop-form">
        ${isReg ? `<div><label>Full Name</label><input name="full_name" required placeholder="Ramesh Gowda" /></div><div><label>District</label><input name="district" value="Davangere" /></div>` : ""}
        <div><label>Email</label><input type="email" name="email" required placeholder="farmer@example.com" /></div>
        <div><label>Password</label><input type="password" name="password" required minlength="8" placeholder="Min 8 characters" /></div>
        <button type="submit">${isReg ? "Register & Continue" : "Sign In"}</button>
      </form>
      <p style="margin-top:14px;"><a href="#" id="toggleMode" style="color:#39ff88;">${isReg ? "Already have an account? Sign In" : "New farmer? Create Account"}</a></p>
    `;
    document.getElementById("toggleMode").addEventListener("click", (e) => { e.preventDefault(); mode = isReg ? "login" : "register"; draw(); });
    document.getElementById("authForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = Object.fromEntries(new FormData(e.target).entries());
      payload.preferred_language = getLang();
      try {
        const res = await apiRequest(isReg ? "/api/auth/register" : "/api/auth/login", { method: "POST", body: payload });
        setToken(res.access_token); setStoredUser(res.user); renderPage();
        if (nextTool) openModal(nextTool);
      } catch (err) { document.getElementById("authErr").innerHTML = `<div class="alert alert-danger">${esc(err.message)}</div>`; }
    });
  };
  draw();
}

function renderDiseaseModal(el) {
  el.innerHTML = `
    <h2>🌿 Plant Disease Detector</h2>
    <p>Upload or capture a leaf photo for ONNX EfficientNet diagnosis (English & ಕನ್ನಡ).</p>
    <form id="scanForm" style="margin-top:18px;">
      <div class="upload-options"><label class="upload-btn">📷 Choose / Capture Leaf Image <input type="file" id="leafFile" name="file" accept="image/jpeg,image/png,image/webp" capture="environment" hidden required /></label></div>
      <div class="image-preview"><img id="leafPrev" alt="Preview" /></div>
      <button type="submit" class="analyze-btn">Analyze Leaf →</button>
    </form>
    <div id="diseaseResult" style="display:none;"></div>
  `;
  document.getElementById("leafFile").addEventListener("change", (e) => {
    const f = e.target.files[0];
    if (f) { const img = document.getElementById("leafPrev"); img.src = URL.createObjectURL(f); img.style.display = "block"; }
  });
  document.getElementById("scanForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = document.getElementById("diseaseResult");
    out.style.display = "block"; out.innerHTML = `<p>Analyzing leaf image...</p>`;
    try {
      const res = await apiRequest("/api/analyze", { method: "POST", body: new FormData(e.target) });
      if (!res.available) { out.innerHTML = `<div class="alert alert-warn"><strong>Model Unavailable:</strong> ${esc(res.message)}</div>`; return; }
      const g = res.guidance || {};
      out.innerHTML = `<h3>${esc(res.predicted_class)} (${(res.confidence * 100).toFixed(1)}%)</h3><div class="kannada-section"><h2>ಕನ್ನಡ ಮಾಹಿತಿ</h2><p>${esc(g.symptoms_kn)}</p><p>${esc(g.treatment_kn)}</p></div><div class="english-section"><h2>English Guidance</h2><p>${esc(g.symptoms_en)}</p><p>${esc(g.treatment_en)}</p></div><a class="upload-btn" href="/api/disease-scans/${res.scan_id}/report" target="_blank">Download PDF Report</a>`;
    } catch (err) { out.innerHTML = `<div class="alert alert-danger">${esc(err.message)}</div>`; }
  });
}



function renderCropModal(el) {
  el.innerHTML = `
    <h2>🌾 Crop Recommendation</h2>

    <form id="cropForm" class="crop-form">
      <div>
        <label>Nitrogen (N)</label>
        <input type="number" step="0.1" name="nitrogen" value="90" required />
      </div>

      <div>
        <label>Phosphorus (P)</label>
        <input type="number" step="0.1" name="phosphorus" value="42" required />
      </div>

      <div>
        <label>Potassium (K)</label>
        <input type="number" step="0.1" name="potassium" value="43" required />
      </div>

      <div>
        <label>Temperature (°C)</label>
        <input type="number" step="0.1" name="temperature" value="26" required />
      </div>

      <div>
        <label>Humidity (%)</label>
        <input type="number" step="0.1" name="humidity" value="72" required />
      </div>

      <div>
        <label>Soil pH</label>
        <input type="number" step="0.1" min="0" max="14" name="ph" value="6.5" required />
      </div>

      <div style="grid-column:1/-1;">
        <label>Rainfall (mm)</label>
        <input type="number" step="0.1" min="0" name="rainfall" value="110" required />
      </div>

      <button type="submit" id="cropSubmitBtn">
        Get Crop Recommendation →
      </button>
    </form>

    <div id="cropResult" style="margin-top:18px;"></div>
  `;

  const form = el.querySelector("#cropForm");
  const result = el.querySelector("#cropResult");
  const button = el.querySelector("#cropSubmitBtn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!form.reportValidity()) return;

    const values = Object.fromEntries(new FormData(form).entries());
    const body = {};

    for (const key of Object.keys(values)) {
      body[key] = Number(values[key]);
    }

    if (Object.values(body).some(value => !Number.isFinite(value))) {
      result.innerHTML =
        '<div class="alert alert-warn">Please enter valid numeric values.</div>';
      return;
    }

    button.disabled = true;
    button.textContent = "⏳ Finding suitable crops...";
    result.innerHTML = "<p>Analyzing your soil and climate details...</p>";

    try {
      const res = await apiRequest("/api/recommend-crop", {
        method: "POST",
        body
      });

      if (!res || !res.recommended_crop) {
        throw new Error("The server did not return a crop recommendation.");
      }

      const predictions = Array.isArray(res.top_predictions)
        ? res.top_predictions
        : [];

      const isMLModel = res.ml_model_available === true;

      const season = res.season || "Varies by region";

      result.innerHTML = `
        <div class="english-section">
          <h2>🌾 Recommended Crop</h2>

          <h3>${esc(res.recommended_crop)}</h3>

          <p><strong>Kannada:</strong>
            ${esc(res.crop_kn || "Not available")}
          </p>

          <p><strong>Suitable Season:</strong>
            ${esc(season)}
          </p>

          <p><strong>Suitability Details:</strong>
            ${esc(res.suitability_explanation || "No explanation available.")}
          </p>

          ${predictions.length ? `
            <h3>Other Suitable Crops</h3>

            ${predictions.map(item => {
              const cropName = item.crop || "Crop";

              const probability = Number(item.probability);

              const hasProbability =
                isMLModel &&
                item.probability !== null &&
                item.probability !== undefined &&
                Number.isFinite(probability);

              const score = Number(item.agronomic_match_score);

              return `
                <div class="card" style="margin:10px 0;padding:12px;">
                  <strong>${esc(cropName)}</strong>

                  ${item.crop_kn ? `
                    <p>${esc(item.crop_kn)}</p>
                  ` : ""}

                  ${hasProbability ? `
                    <p>
                      <strong>Model probability:</strong>
                      ${(probability * 100).toFixed(2)}%
                    </p>
                  ` : (!isMLModel && Number.isFinite(score) ? `
                    <p>
                      <strong>Agronomic suitability score:</strong>
                      ${score.toFixed(3)}
                    </p>
                  ` : "")}
                </div>
              `;
            }).join("")}
          ` : ""}

          ${isMLModel ? `
            <div class="alert alert-info" style="margin-top:12px;">
              <strong>🤖 Machine Learning Model Active</strong>
              <p>Crop predictions are generated using the trained Random Forest model.</p>
              <p>Model probabilities are estimates based on the training dataset, not guarantees of crop success.</p>
            </div>
          ` : `
            ${res.notice ? `
              <div class="alert alert-warn" style="margin-top:12px;">
                <strong>ℹ️ Recommendation Information</strong>
                <p>${esc(res.notice)}</p>
              </div>
            ` : ""}
          `}
        </div>
      `;
    } catch (error) {
      result.innerHTML = `
        <div class="alert alert-danger">
          <strong>Recommendation failed</strong>
          <p>${esc(error.message || "Unable to get crop recommendation.")}</p>
        </div>
      `;
    } finally {
      button.disabled = false;
      button.textContent = "Get Crop Recommendation →";
    }
  });
}


function renderSoilModal(el) {
  el.innerHTML = `
    <div class="soil-dashboard">
      <div class="soil-header">
        <div>
          <span class="soil-eyebrow">AGRI BY TECH-AI</span>
          <h2>🧪 Soil Intelligence</h2>
          <p>Analyze soil nutrients and understand your soil health.</p>
        </div>
        <div class="soil-header-icon">🌱</div>
      </div>

      <div class="soil-info">
        <strong>📋 Soil Test Details</strong>
        <p>Enter your soil test values below to get an analysis and farming recommendations.</p>
      </div>

      <form id="soilForm" class="soil-form">
        <div class="soil-input-grid">
          <div class="soil-field">
            <label for="soilN">Nitrogen (N) <span>kg/ha</span></label>
            <input id="soilN" type="number" name="nitrogen"
              value="240" min="0" step="any" required />
          </div>

          <div class="soil-field">
            <label for="soilP">Phosphorus (P) <span>kg/ha</span></label>
            <input id="soilP" type="number" name="phosphorus"
              value="18" min="0" step="any" required />
          </div>

          <div class="soil-field">
            <label for="soilK">Potassium (K) <span>kg/ha</span></label>
            <input id="soilK" type="number" name="potassium"
              value="190" min="0" step="any" required />
          </div>

          <div class="soil-field">
            <label for="soilPH">Soil pH</label>
            <input id="soilPH" type="number" name="ph"
              value="6.7" min="0" max="14" step="0.1" required />
          </div>
        </div>

        <button type="submit" class="soil-analyze-btn">
          🔍 Analyze Soil Health →
        </button>
      </form>

      <div id="soilRes" class="soil-results">
        <div class="soil-empty-state">
          <span>🌿</span>
          <strong>Ready to analyze your soil?</strong>
          <p>Enter your soil values and click Analyze Soil Health.</p>
        </div>
      </div>
    </div>
  `;

  const form = el.querySelector("#soilForm");
  const result = el.querySelector("#soilRes");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const values = Object.fromEntries(new FormData(form).entries());

    const payload = {
      nitrogen: Number(values.nitrogen),
      phosphorus: Number(values.phosphorus),
      potassium: Number(values.potassium),
      ph: Number(values.ph),
      measurement_source: "manual_estimate"
    };

    if (
      !Object.values(payload).slice(0, 4).every(Number.isFinite) ||
      payload.nitrogen < 0 ||
      payload.phosphorus < 0 ||
      payload.potassium < 0 ||
      payload.ph < 0 ||
      payload.ph > 14
    ) {
      result.innerHTML = `
        <div class="soil-error">
          ⚠️ Please enter valid soil values. pH must be between 0 and 14.
        </div>`;
      return;
    }

    const button = form.querySelector("button[type='submit']");
    button.disabled = true;
    button.textContent = "⏳ Analyzing Soil...";
    result.innerHTML = `
      <div class="soil-loading">
        <span>🔬</span>
        <p>Analyzing your soil nutrient levels...</p>
      </div>`;

    try {
      const res = await apiRequest("/api/soil/analyze", {
        method: "POST",
        body: payload
      });

      if (!res || !res.nutrients || !res.ph) {
        throw new Error("The soil analysis response is incomplete.");
      }

      const nutrients = res.nutrients;
      const items = [
        { key: "nitrogen", short: "N", name: "Nitrogen", icon: "🌿" },
        { key: "phosphorus", short: "P", name: "Phosphorus", icon: "🌱" },
        { key: "potassium", short: "K", name: "Potassium", icon: "🍃" }
      ];

      const statusClass = (status) => {
        const value = String(status || "").toLowerCase();
        if (value.includes("low") || value.includes("deficient")) return "low";
        if (value.includes("high") || value.includes("excess")) return "high";
        if (value.includes("optimal") || value.includes("medium") || value.includes("adequate") || value.includes("normal")) return "good";
        return "neutral";
      };

      const nutrientCards = items.map(item => {
        const data = nutrients[item.key] || {};
        const status = data.status || "Not available";

        return `
          <div class="soil-nutrient-card">
            <div class="soil-nutrient-top">
              <span>${item.icon} ${item.name}</span>
              <span class="soil-status ${statusClass(status)}">${esc(status)}</span>
            </div>
            <div class="soil-nutrient-value">
              ${esc(data.value ?? "—")}
              <small>kg/ha</small>
            </div>
            <div class="soil-nutrient-code">${item.short}</div>
          </div>`;
      }).join("");

      const recommendations = Array.isArray(res.recommendations)
        ? res.recommendations
        : [];

      result.innerHTML = `
        <div class="soil-result-heading">
          <span class="soil-eyebrow">ANALYSIS COMPLETE</span>
          <h3>📊 Your Soil Health Report</h3>
          <p>Results based on the values you entered.</p>
        </div>

        <div class="soil-nutrient-grid">
          ${nutrientCards}
        </div>

        <div class="soil-ph-card">
          <div>
            <span class="soil-ph-label">SOIL ACIDITY / ALKALINITY</span>
            <h3>Soil pH Level</h3>
          </div>
          <div class="soil-ph-value">
            ${esc(payload.ph.toFixed(1))}
            <span>${esc(res.ph.status || "Not available")}</span>
          </div>
        </div>

        <section class="soil-chart-section">
          <h3>📈 Nutrient Comparison</h3>
          ${renderBarChart([
            { label: "N", value: nutrients.nitrogen.value },
            { label: "P", value: nutrients.phosphorus.value },
            { label: "K", value: nutrients.potassium.value }
          ])}
        </section>

        <section class="soil-advice-section">
          <h3>🌾 Soil Improvement Recommendations</h3>
          ${
            recommendations.length
              ? `<ul class="soil-recommendation-list">
                  ${recommendations.map(item => `
                    <li>
                      <span>✓</span>
                      <p>${esc(item)}</p>
                    </li>
                  `).join("")}
                </ul>`
              : `<p>No additional recommendations were returned by the analyzer.</p>`
          }
        </section>

        <div class="soil-report-note">
          <strong>💡 Important:</strong>
          This report is based on the entered soil values. For fertilizer application,
          confirm results with a laboratory soil test and local agricultural experts.
        </div>
      `;

    } catch (error) {
      result.innerHTML = `
        <div class="soil-error">
          <strong>❌ Soil analysis failed</strong>
          <p>${esc(error.message || "Please try again.")}</p>
        </div>`;
    } finally {
      button.disabled = false;
      button.textContent = "🔍 Analyze Soil Health →";
    }
  });
}




function renderWeatherModal(el) {
  el.innerHTML = `
    <div class="weather-dashboard">
      <div class="weather-header">
        <div>
          <span class="weather-eyebrow">AGRI BY TECH-AI</span>
          <h2>🌤️ Weather Intelligence</h2>
          <p>Live weather updates and smart farming guidance.</p>
        </div>
        <div class="weather-header-icon">🌱</div>
      </div>

      <form id="wForm" class="weather-search">
        <input name="location" value="Davangere"
          placeholder="Enter city or district" required />
        <button type="submit">🔍 Check Weather</button>
      </form>

      <div id="wOut" class="weather-results">
        <p>⏳ Loading weather information...</p>
      </div>
    </div>
  `;

  const form = el.querySelector("#wForm");
  const out = el.querySelector("#wOut");

  const run = async (location) => {
    out.innerHTML = `<p class="weather-loading">⏳ Fetching weather for ${esc(location)}...</p>`;

    try {
      const res = await apiRequest(
        `/api/weather?location=${encodeURIComponent(location)}`
      );

      if (!res || !res.available) {
        out.innerHTML = `
          <div class="weather-error">
            ${esc(res?.error || "Weather information is unavailable.")}
          </div>`;
        return;
      }

      const current = res.current || {};
      const daily = res.daily || {};
      const alerts = res.alerts || [];
      const advice = res.farming_advisory || [];

      const forecast = (daily.time || []).map((date, index) => `
        <div class="forecast-card">
          <strong>${esc(date)}</strong>
          <div class="forecast-icon">🌤️</div>
          <p>High <b>${esc(daily.temperature_2m_max?.[index] ?? "—")}°C</b></p>
          <p>Low <b>${esc(daily.temperature_2m_min?.[index] ?? "—")}°C</b></p>
          <p>🌧️ ${esc(daily.precipitation_sum?.[index] ?? "—")} mm</p>
          <p>☔ ${esc(daily.precipitation_probability_max?.[index] ?? "—")}%</p>
        </div>
      `).join("");

      out.innerHTML = `
        <div class="weather-location">
          <span>📍 ${esc(res.location_name || location)}</span>
          <span class="weather-live">${res.stale ? "Cached data" : "● Weather available"}</span>
        </div>

        ${res.stale ? `
          <div class="weather-warning">
            ⚠️ ${esc(res.warning || "Showing previously cached weather information.")}
          </div>
        ` : ""}

        <section class="current-weather-card">
          <div>
            <span class="weather-label">CURRENT WEATHER</span>
            <h2>${esc(res.weather_description || "Current conditions")}</h2>
            <div class="weather-temperature">
              ${esc(current.temperature_2m ?? "—")}<span>°C</span>
            </div>
            <p>📍 ${esc(res.location_name || location)}</p>
          </div>
          <div class="current-weather-icon">🌤️</div>
        </section>

        <section class="weather-stats">
          <div class="weather-stat">
            <span>💧</span>
            <small>Humidity</small>
            <strong>${esc(current.relative_humidity_2m ?? "—")}%</strong>
          </div>
          <div class="weather-stat">
            <span>💨</span>
            <small>Wind Speed</small>
            <strong>${esc(current.wind_speed_10m ?? "—")} km/h</strong>
          </div>
          <div class="weather-stat">
            <span>🌧️</span>
            <small>Rainfall</small>
            <strong>${esc(current.precipitation ?? "—")} mm</strong>
          </div>
        </section>

        <section class="weather-section">
          <h3>⚠️ Weather Alerts</h3>
          ${alerts.length ? alerts.map(alert => `
            <div class="weather-alert">
              <strong>${esc(alert.title || "Weather alert")}</strong>
              <p>${esc(alert.message || "")}</p>
            </div>
          `).join("") : `
            <div class="weather-success">✅ No special weather alerts currently.</div>
          `}
        </section>

        <section class="weather-section">
          <h3>🌱 Smart Farming Advisory</h3>
          <div class="advisory-grid">
            ${advice.length ? advice.map(item => `
              <div class="advisory-card">
                <span class="advisory-icon">🌿</span>
                <div>
                  <strong>${esc(typeof item === "string" ? "Farming recommendation" : item.title || "Farming recommendation")}</strong>
                  <p>${esc(typeof item === "string" ? item : item.message || item.description || item.advice || "Follow local field conditions.")}</p>
                </div>
              </div>
            `).join("") : `
              <p>Farming advice is not available for this forecast.</p>
            `}
          </div>
        </section>

        <section class="weather-section">
          <h3>📊 Temperature Forecast</h3>
          ${renderTempForecastChart(
            daily.time || [],
            daily.temperature_2m_max || [],
            daily.temperature_2m_min || []
          )}
        </section>

        <section class="weather-section">
          <h3>📅 7-Day Forecast</h3>
          <div class="forecast-grid">
            ${forecast || "<p>Forecast information unavailable.</p>"}
          </div>
        </section>

        <p class="weather-disclaimer">
          Weather information is advisory. Check local field conditions
          before making irrigation or spraying decisions.
        </p>
      `;
    } catch (error) {
      out.innerHTML = `
        <div class="weather-error">
          <strong>Weather request failed</strong>
          <p>${esc(error.message || "Please try again.")}</p>
        </div>`;
    }
  };

  form.addEventListener("submit", event => {
    event.preventDefault();
    const location = new FormData(form).get("location").trim();
    if (location) run(location);
  });

  run("Davangere");
}





function renderMarketModal(el) {
  el.innerHTML = `
    <div class="market-dashboard">

      <div class="market-header">
        <div>
          <span class="market-eyebrow">AGRI BY TECH-AI • MARKET INTELLIGENCE</span>
          <h2>🌾 Indian Mandi Prices</h2>
          <p>Explore agricultural commodity prices across Indian markets.</p>
        </div>
        <div class="market-header-icon">💰</div>
      </div>

      <form id="mForm" class="market-search-form">
        <h3>🔎 Find Market Prices</h3>

        <div class="market-filter-grid">
          <div class="market-field">
            <label>🇮🇳 State</label>
            <select name="state" required>
              <option value="Karnataka" selected>Karnataka</option>
              <option value="Andhra Pradesh">Andhra Pradesh</option>
              <option value="Telangana">Telangana</option>
              <option value="Tamil Nadu">Tamil Nadu</option>
              <option value="Kerala">Kerala</option>
              <option value="Maharashtra">Maharashtra</option>
              <option value="Goa">Goa</option>
              <option value="Gujarat">Gujarat</option>
              <option value="Rajasthan">Rajasthan</option>
              <option value="Madhya Pradesh">Madhya Pradesh</option>
              <option value="Uttar Pradesh">Uttar Pradesh</option>
              <option value="Punjab">Punjab</option>
              <option value="Haryana">Haryana</option>
              <option value="Bihar">Bihar</option>
              <option value="West Bengal">West Bengal</option>
              <option value="Odisha">Odisha</option>
              <option value="Chhattisgarh">Chhattisgarh</option>
              <option value="Jharkhand">Jharkhand</option>
              <option value="Assam">Assam</option>
              <option value="Himachal Pradesh">Himachal Pradesh</option>
              <option value="Uttarakhand">Uttarakhand</option>
            </select>
          </div>

          <div class="market-field">
            <label>📍 District</label>
            <input name="district" placeholder="e.g. Davangere" />
          </div>

          <div class="market-field market-full">
            <label>🌱 Select Commodity</label>
            <select name="commodity">
              <option value="">All Commodities</option>
              <option value="Maize">🌽 Maize</option>
              <option value="Rice">🌾 Rice</option>
              <option value="Wheat">🌾 Wheat</option>
              <option value="Ragi">Ragi</option>
              <option value="Jowar">Jowar</option>
              <option value="Bajra">Bajra</option>
              <option value="Cotton">Cotton</option>
              <option value="Groundnut">Groundnut</option>
              <option value="Soybean">Soybean</option>
              <option value="Chickpea">Chickpea</option>
              <option value="Pigeon Pea">Pigeon Pea</option>
              <option value="Sugarcane">Sugarcane</option>
              <option value="Tomato">🍅 Tomato</option>
              <option value="Onion">🧅 Onion</option>
              <option value="Potato">🥔 Potato</option>
              <option value="Banana">🍌 Banana</option>
              <option value="Chilli">Chilli</option>
              <option value="Turmeric">Turmeric</option>
              <option value="Sunflower">Sunflower</option>
            </select>
          </div>
        </div>

        <button type="submit" id="marketSearchBtn">
          🔍 Search Mandi Prices →
        </button>
      </form>

      <div id="mOut" class="market-results">
        <div class="market-empty">
          <span>📊</span>
          <h3>Market prices at your fingertips</h3>
          <p>Select a state, district and commodity to explore available market records.</p>
        </div>
      </div>

      <p class="market-footer">
        Source: Market records returned by the configured AGMARKNET data service.
        Prices and dates depend on source availability.
      </p>
    </div>
  `;

  const form = el.querySelector("#mForm");
  const out = el.querySelector("#mOut");
  const searchBtn = el.querySelector("#marketSearchBtn");

  const run = async (params) => {
    searchBtn.disabled = true;
    searchBtn.textContent = "⏳ Fetching Market Prices...";

    out.innerHTML = `
      <div class="market-empty">
        <span>⏳</span>
        <h3>Fetching market information</h3>
        <p>Please wait while we retrieve available mandi records.</p>
      </div>
    `;

    try {
      const query = new URLSearchParams(params).toString();

      const res = await apiRequest(
        `/api/market-prices?${query}`
      );

      if (!res || !res.available) {
        out.innerHTML = `
          <div class="alert alert-warn">
            <h3>⚠️ Market Data Unavailable</h3>
            <p>${esc(res?.message || "Unable to fetch market prices.")}</p>
            <p>Please try again later.</p>
          </div>
        `;
        return;
      }

      // Safely read market records from API response
      const records = Array.isArray(res.records)
        ? res.records
        : [];

      if (records.length === 0) {
        out.innerHTML = `
          <div class="farm-empty">
            <div style="font-size:45px;">🔎</div>
            <h3>No matching market records</h3>
            <p>No prices were found for this particular search.</p>
            <p>Try another nearby district or commodity.</p>
          </div>
        `;
        return;
      }

      // Calculate price statistics
      const prices = records
        .map(r => Number(r.modal_price))
        .filter(n => Number.isFinite(n) && n >= 0);

      const avgPrice = prices.length
        ? prices.reduce((a, b) => a + b, 0) / prices.length
        : null;

      const minPrices = records
        .map(r => Number(r.min_price))
        .filter(n => Number.isFinite(n) && n >= 0);

      const maxPrices = records
        .map(r => Number(r.max_price))
        .filter(n => Number.isFinite(n) && n >= 0);

      const formatPrice = value =>
        value !== null &&
        value !== undefined &&
        value !== "" &&
        Number.isFinite(Number(value))
          ? "₹" + Number(value).toLocaleString("en-IN")
          : "—";

      out.innerHTML = `
        <div class="market-results-heading">
          <div>
            <span class="market-eyebrow">MARKET REPORT</span>
            <h3>📈 Available Mandi Prices</h3>
            <p>${esc(params.district || "All districts")}, ${esc(params.state || "")}</p>
          </div>

          <span class="market-record-count">
            ${records.length} Records
          </span>
        </div>

        <div class="market-summary-grid">

          <div class="market-summary-card">
            <span>📉 Lowest Price</span>
            <strong>
              ${minPrices.length
                ? formatPrice(Math.min(...minPrices))
                : "—"}
            </strong>
            <small>Among returned records</small>
          </div>

          <div class="market-summary-card">
            <span>📈 Highest Price</span>
            <strong>
              ${maxPrices.length
                ? formatPrice(Math.max(...maxPrices))
                : "—"}
            </strong>
            <small>Among returned records</small>
          </div>

          <div class="market-summary-card">
            <span>💰 Average Modal Price</span>
            <strong>
              ${avgPrice !== null
                ? formatPrice(avgPrice)
                : "—"}
            </strong>
            <small>Based on available records</small>
          </div>

        </div>

        <div class="market-table-heading">
          <h3>🏪 Mandi-wise Price Details</h3>
          <span>Prices as reported by source</span>
        </div>

        <div class="market-table-wrap">
          <table class="market-table">
            <thead>
              <tr>
                <th>Market</th>
                <th>Commodity</th>
                <th>Min Price</th>
                <th>Max Price</th>
                <th>Modal Price</th>
              </tr>
            </thead>

            <tbody>
              ${records.map(r => `
                <tr>
                  <td>
                    <strong>${esc(r.market || "—")}</strong>
                  </td>

                  <td>${esc(r.commodity || "—")}</td>

                  <td>${formatPrice(r.min_price)}</td>

                  <td>${formatPrice(r.max_price)}</td>

                  <td class="market-modal-price">
                    ${formatPrice(r.modal_price)}
                  </td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>

        <p class="market-disclaimer">
          ℹ️ Prices are displayed as received from the market data service.
          Check the reported market date and unit before making selling decisions.
        </p>
      `;

    } catch (error) {
      out.innerHTML = `
        <div class="market-error">
          <h3>❌ Unable to fetch market prices</h3>
          <p>${esc(error.message || "Please try again later.")}</p>
        </div>
      `;

    } finally {
      searchBtn.disabled = false;
      searchBtn.textContent = "🔍 Search Mandi Prices →";
    }
  };

  form.addEventListener("submit", event => {
    event.preventDefault();

    const params = {};

    for (const [key, value] of new FormData(form).entries()) {
      if (typeof value === "string" && value.trim()) {
        params[key] = value.trim();
      }
    }

    run(params);
  });

  // Initial market data load
  run({ state: "Karnataka" });
}




function renderIrrigationModal(el) {
  el.innerHTML = `
    <div class="irrigation-dashboard">
      <div class="irrigation-header">
        <div>
          <span class="irrigation-eyebrow">AGRI BY TECH-AI • FAO-56</span>
          <h2>💧 Smart Irrigation Advisor</h2>
          <p>Intelligent water management for healthier crops.</p>
        </div>
        <div class="irrigation-header-icon">🌱</div>
      </div>

      <form id="irrForm" class="irrigation-form">
        <h3>🌾 Farm Information</h3>

        <div class="irrigation-input-grid">
          <div class="irrigation-field">
  <label>🌾 Select Crop</label>
  <select name="crop" required>
    <option value="Maize" selected>🌽 Maize</option>
    <option value="Rice">🌾 Rice</option>
    <option value="Wheat">🌾 Wheat</option>
    <option value="Ragi">🌱 Ragi (Finger Millet)</option>
    <option value="Jowar">🌾 Jowar (Sorghum)</option>
    <option value="Bajra">🌾 Bajra (Pearl Millet)</option>
    <option value="Sugarcane">🎋 Sugarcane</option>
    <option value="Cotton">🌿 Cotton</option>
    <option value="Groundnut">🥜 Groundnut</option>
    <option value="Soybean">🌱 Soybean</option>
    <option value="Chickpea">🫘 Chickpea</option>
    <option value="Pigeonpea">🌱 Pigeonpea (Tur)</option>
    <option value="Tomato">🍅 Tomato</option>
    <option value="Potato">🥔 Potato</option>
    <option value="Onion">🧅 Onion</option>
    <option value="Banana">🍌 Banana</option>
    <option value="Chilli">🌶️ Chilli</option>
    <option value="Sunflower">🌻 Sunflower</option>
    <option value="Jute">🌿 Jute</option>
    <option value="Other">Other</option>
  </select>
</div>
          <div class="irrigation-field">
            <label>Farm Area (Acres)</label>
            <input type="number" min="0.01" max="100000"
              step="0.1" name="field_area_acres" value="2.5" required />
          </div>

          <div class="irrigation-field">
            <label>Recent Rainfall (mm)</label>
            <input type="number" min="0" step="0.1"
              name="recent_rainfall_mm" value="8" />
          </div>

          <div class="irrigation-field">
            <label>Forecast Rainfall (mm)</label>
            <input type="number" min="0" step="0.1"
              name="forecast_rainfall_mm" value="5" />
          </div>
        </div>

        <button type="submit" id="irrSubmit">
          💧 Calculate Water Requirement →
        </button>
      </form>

      <div id="irrOut" class="irrigation-results">
        <div class="irrigation-placeholder">
          <span>💦</span>
          <h3>Ready to calculate</h3>
          <p>Enter your farm details to calculate the irrigation requirement.</p>
        </div>
      </div>

      <p class="irrigation-footer">
        Irrigation guidance is an estimate. Actual water needs depend on
        soil moisture, crop growth stage, irrigation efficiency and local conditions.
      </p>
    </div>
  `;

  const form = el.querySelector("#irrForm");
  const out = el.querySelector("#irrOut");
  const submit = el.querySelector("#irrSubmit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!form.reportValidity()) return;

    const r = Object.fromEntries(new FormData(form).entries());

    const area = Number(r.field_area_acres);
    const recentRain = Number(r.recent_rainfall_mm || 0);
    const forecastRain = Number(r.forecast_rainfall_mm || 0);

    if (!r.crop.trim() || !Number.isFinite(area) || area <= 0 ||
        !Number.isFinite(recentRain) || recentRain < 0 ||
        !Number.isFinite(forecastRain) || forecastRain < 0) {
      out.innerHTML = `
        <div class="irrigation-error">
          Please enter valid crop, area and rainfall values.
        </div>`;
      return;
    }

    submit.disabled = true;
    submit.textContent = "⏳ Calculating...";
    out.innerHTML = `
      <div class="irrigation-placeholder">
        💧 Analysing your farm information...
      </div>`;

    try {
      const res = await apiRequest("/api/irrigation/calculate", {
        method: "POST",
        body: {
          crop: r.crop.trim(),
          field_area_acres: area,
          soil_type: "Red Loam",
          growth_stage: "mid_season",
          recent_rainfall_mm: recentRain,
          forecast_rainfall_mm: forecastRain
        }
      });

      const net = Number(res.net_irrigation_req_mm_week);
      const volume = Number(res.net_volume_liters_week);

      if (!Number.isFinite(net) || !Number.isFinite(volume)) {
        throw new Error("The server returned invalid irrigation calculations.");
      }

      if (net < 0 || volume < 0) {
        out.innerHTML = `
          <div class="irrigation-warning">
            <h3>⚠️ Calculation needs verification</h3>
            <p>The backend returned a negative irrigation requirement.
            A negative value should not be used as a water application
            recommendation.</p>
            <p>Please check the rainfall adjustment and crop water
            requirement calculation in the backend.</p>
          </div>`;
        return;
      }

      const guidance = res.schedule_guidance || 
        "Follow local soil moisture and crop conditions.";

      out.innerHTML = `
        <div class="irrigation-result-header">
          <div>
            <span>YOUR IRRIGATION REPORT</span>
            <h3>💧 Water Requirement</h3>
          </div>
          <span class="irrigation-status">✓ Calculated</span>
        </div>

        <div class="irrigation-main-result">
          <span>Net Irrigation Requirement</span>
          <div class="irrigation-number">
            ${net.toFixed(2)} <small>mm/week</small>
          </div>
          <p>Estimated weekly requirement for your farm</p>
        </div>

        <div class="irrigation-metric-grid">
          <div class="irrigation-metric">
            <span>💦</span>
            <small>Total Water Volume</small>
            <strong>${volume.toLocaleString("en-IN", {
              maximumFractionDigits: 2
            })} L</strong>
          </div>

          <div class="irrigation-metric">
            <span>🌾</span>
            <small>Farm Area</small>
            <strong>${area} Acres</strong>
          </div>

          <div class="irrigation-metric">
            <span>🌧️</span>
            <small>Recent Rainfall</small>
            <strong>${recentRain} mm</strong>
          </div>

          <div class="irrigation-metric">
            <span>☁️</span>
            <small>Forecast Rainfall</small>
            <strong>${forecastRain} mm</strong>
          </div>
        </div>

        <div class="irrigation-guidance">
          <h3>📋 Irrigation Guidance</h3>
          <p>${esc(guidance)}</p>
        </div>

        <div class="irrigation-note">
          <strong>🌱 Farmer Tip</strong>
          <p>Check soil moisture before irrigation. Avoid unnecessary
          watering and consider expected rainfall.</p>
        </div>
      `;
    } catch (error) {
      out.innerHTML = `
        <div class="irrigation-error">
          <strong>❌ Calculation failed</strong>
          <p>${esc(error.message || "Please try again.")}</p>
        </div>`;
    } finally {
      submit.disabled = false;
      submit.textContent = "💧 Calculate Water Requirement →";
    }
  });
}



function renderYieldModal(el) {
  const districts = [
    "Bagalkot", "Ballari", "Belagavi", "Bengaluru Rural",
    "Bengaluru Urban", "Bidar", "Chamarajanagar",
    "Chikkaballapur", "Chikkamagaluru", "Chitradurga",
    "Dakshina Kannada", "Davangere", "Dharwad", "Gadag",
    "Hassan", "Haveri", "Kalaburagi", "Kodagu", "Kolar",
    "Koppal", "Mandya", "Mysuru", "Raichur", "Ramanagara",
    "Shivamogga", "Tumakuru", "Udupi", "Uttara Kannada",
    "Vijayanagara", "Vijayapura", "Yadgir"
  ];

  const cropGroups = {
    "🌾 Cereal Crops": [
      ["rice", "Rice (Paddy)"], ["maize", "Maize"],
      ["wheat", "Wheat"], ["ragi", "Ragi (Finger Millet)"],
      ["jowar", "Jowar (Sorghum)"], ["bajra", "Bajra"],
      ["barley", "Barley"], ["foxtail_millet", "Foxtail Millet"]
    ],
    "🌱 Pulses": [
      ["chickpea", "Chickpea (Bengal Gram)"],
      ["pigeonpea", "Pigeon Pea (Tur Dal)"],
      ["green_gram", "Green Gram (Moong)"],
      ["black_gram", "Black Gram (Urad)"],
      ["lentil", "Lentil (Masoor)"], ["cowpea", "Cowpea"],
      ["field_pea", "Field Pea"]
    ],
    "🌻 Oilseed Crops": [
      ["groundnut", "Groundnut"], ["soybean", "Soybean"],
      ["sunflower", "Sunflower"], ["mustard", "Mustard"],
      ["sesame", "Sesame"], ["castor", "Castor"],
      ["safflower", "Safflower"]
    ],
    "🏭 Commercial Crops": [
      ["sugarcane", "Sugarcane"], ["cotton", "Cotton"],
      ["jute", "Jute"], ["tobacco", "Tobacco"]
    ],
    "🥕 Vegetable Crops": [
      ["tomato", "Tomato"], ["potato", "Potato"],
      ["onion", "Onion"], ["chilli", "Chilli"],
      ["brinjal", "Brinjal"], ["cabbage", "Cabbage"],
      ["cauliflower", "Cauliflower"], ["okra", "Okra"],
      ["carrot", "Carrot"], ["beans", "Beans"],
      ["cucumber", "Cucumber"], ["pumpkin", "Pumpkin"]
    ],
    "🍉 Fruit Crops": [
      ["banana", "Banana"], ["mango", "Mango"],
      ["papaya", "Papaya"], ["grapes", "Grapes"],
      ["pomegranate", "Pomegranate"],
      ["watermelon", "Watermelon"], ["orange", "Orange"],
      ["guava", "Guava"]
    ]
  };

  el.innerHTML = `
    <div class="yield-dashboard">
      <div class="yield-hero">
        <div>
          <span class="yield-eyebrow">AGRI BY TECH-AI • SMART FARMING</span>
          <h2>🌾 Crop Yield Estimator</h2>
          <p>Estimate your farm's potential production using agricultural data.</p>
        </div>
        <div class="yield-hero-icon">🌱</div>
      </div>

      <div class="yield-info-strip">
        <span>📊 Production Estimate</span>
        <span>📍 Karnataka Districts</span>
        <span>🌦️ Seasonal Analysis</span>
      </div>

      <form id="yForm" class="yield-form">
        <div class="yield-section-heading">
          <span>01</span>
          <div>
            <h3>Crop & Land Details</h3>
            <p>Select your crop and enter your farm information.</p>
          </div>
        </div>

        <div class="yield-grid">
          <div class="yield-field">
            <label for="yieldCrop">🌾 Select Crop</label>
            <select name="crop" id="yieldCrop" required>
              <option value="">Choose your crop</option>
              ${Object.entries(cropGroups).map(([group, crops]) => `
                <optgroup label="${group}">
                  ${crops.map(([value, label]) =>
                    `<option value="${value}">${label}</option>`
                  ).join("")}
                </optgroup>
              `).join("")}
            </select>
          </div>

          <div class="yield-field">
            <label for="yieldArea">📐 Farm Area (Acres)</label>
            <input type="number" id="yieldArea"
              name="field_area_acres" min="0.1" max="100000"
              step="0.1" placeholder="e.g. 2.5" required />
          </div>

          <div class="yield-field">
            <label for="yieldDistrict">📍 Karnataka District</label>
            <select id="yieldDistrict" name="location" required>
              <option value="">Choose your district</option>
              ${districts.map(d =>
                `<option value="${d}">${d}</option>`
              ).join("")}
            </select>
          </div>

          <div class="yield-field">
            <label for="yieldSeason">🌦️ Farming Season</label>
            <select id="yieldSeason" name="season" required>
              <option value="">Choose season</option>
              <option value="Monsoon">Monsoon (June–September)</option>
              <option value="Winter">Winter (October–February)</option>
              <option value="Summer">Summer (March–May)</option>
            </select>
          </div>
        </div>

        <div class="yield-section-heading yield-second-heading">
          <span>02</span>
          <div>
            <h3>Soil & Irrigation Details</h3>
            <p>Provide basic field conditions for your estimate.</p>
          </div>
        </div>

        <div class="yield-grid">
          <div class="yield-field">
            <label for="yieldPH">🧪 Soil pH Value</label>
            <input type="number" id="yieldPH" name="soil_ph"
              min="0" max="14" step="0.1" value="6.8" required />
            <small>Acceptable input range: 0–14</small>
          </div>

          <div class="yield-field">
            <label for="yieldIrrigation">💧 Irrigation Facility</label>
            <select id="yieldIrrigation" name="irrigation" required>
              <option value="true">💧 Irrigated</option>
              <option value="false">🌧️ Rainfed</option>
            </select>
          </div>
        </div>

        <button type="submit" id="yieldSubmit">
          <span>Estimate Crop Production</span>
          <span>→</span>
        </button>
      </form>

      <div id="yOut" class="yield-output" aria-live="polite"></div>

      <div class="yield-footer">
        <span>🌿</span>
        Estimates are indicative and may vary with local weather,
        soil conditions and farm management.
      </div>
    </div>
  `;

  const form = el.querySelector("#yForm");
  const output = el.querySelector("#yOut");
  const submitBtn = el.querySelector("#yieldSubmit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const crop = form.elements.crop.value;
    const area = Number(form.elements.field_area_acres.value);
    const location = form.elements.location.value;
    const season = form.elements.season.value;
    const soilPH = Number(form.elements.soil_ph.value);
    const irrigation = form.elements.irrigation.value === "true";

    if (!crop || !location || !season ||
        !Number.isFinite(area) || area <= 0 ||
        !Number.isFinite(soilPH) || soilPH < 0 || soilPH > 14) {
      output.innerHTML =
        `<div class="alert alert-warn">Please enter valid farm details.</div>`;
      return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = "<span>⏳ Calculating production...</span>";

    output.innerHTML = `
      <div class="yield-loading">
        <span>🌱</span>
        <p>Analyzing your crop and farm conditions...</p>
      </div>
    `;

    try {
      const res = await apiRequest("/api/yield/estimate", {
        method: "POST",
        body: {
          crop,
          field_area_acres: area,
          location,
          season,
          soil_ph: soilPH,
          irrigation_available: irrigation
        }
      });

      if (!res || res.total_estimated_yield == null || !res.total_range) {
        throw new Error("The server returned an incomplete yield estimate.");
      }

      const factors = res.factors &&
        typeof res.factors === "object"
        ? Object.entries(res.factors).map(([key, value]) => `
            <div class="yield-factor">
              <span>${esc(key.replaceAll("_", " "))}</span>
              <strong>${esc(String(value))}</strong>
            </div>
          `).join("")
        : "";

      const cropName = form.elements.crop.selectedOptions[0].text;

      output.innerHTML = `
        <div class="yield-result">
          <div class="yield-result-top">
            <span>🌾 YOUR PRODUCTION ESTIMATE</span>
            <span class="yield-result-status">Analysis Complete</span>
          </div>

          <h3>${esc(cropName)}</h3>
          <div class="yield-main-number">
            ${esc(String(res.total_estimated_yield))}
            <small>${esc(res.unit || "")}</small>
          </div>
          <p class="yield-range">
            Expected range:
            <strong>${esc(String(res.total_range.min))} –
            ${esc(String(res.total_range.max))} ${esc(res.unit || "")}</strong>
          </p>

          <div class="yield-summary-grid">
            <div><span>Farm Area</span><strong>${esc(String(area))} Acres</strong></div>
            <div><span>District</span><strong>${esc(location)}</strong></div>
            <div><span>Season</span><strong>${esc(season)}</strong></div>
            <div><span>Soil pH</span><strong>${esc(String(soilPH))}</strong></div>
            <div><span>Irrigation</span><strong>${irrigation ? "Available" : "Rainfed"}</strong></div>
          </div>

          ${factors ? `
            <h4>📊 Yield Influencing Factors</h4>
            <div class="yield-factors">${factors}</div>
          ` : ""}

          <div class="yield-disclaimer">
            ⚠️ ${esc(res.limitations ||
              "This is a baseline estimate, not a guaranteed harvest prediction.")}
          </div>
        </div>
      `;
    } catch (err) {
      output.innerHTML = `
        <div class="alert alert-danger">
          ${esc(err.message || "Unable to estimate yield.")}
        </div>
      `;
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML =
        "<span>Estimate Crop Production</span><span>→</span>";
    }
  });
}





async function renderAssistantModal(el) {
  el.innerHTML = `
    <div class="agri-chat">
      <div class="agri-chat-header">
        <div class="agri-chat-avatar">🤖</div>
        <div>
          <h2>Agri AI Assistant</h2>
          <p>Your smart farming companion</p>
        </div>
        <span class="agri-chat-status">● Ready</span>
      </div>

      <div class="agri-chat-welcome">
        🌱 Namaste! Ask me about crops, plant diseases, soil health,
        fertilizers, irrigation and farming.
      </div>

      <div class="chat-box" id="chatBox">
        <p class="chat-empty">Loading your conversation...</p>
      </div>

      <div class="agri-voice-status" id="voiceStatus" aria-live="polite">
        You can type or use the microphone.
      </div>

      <form id="chatForm" class="agri-chat-form">
        <input
          name="question"
          id="assistantQuestion"
          required
          autocomplete="off"
          placeholder="Ask your farming question..."
        />
        <button type="button" id="micButton" class="agri-mic-button"
          title="Speak your question" aria-label="Speak your question">
          🎙️
        </button>
        <button type="submit" id="askButton" class="agri-send-button">
          Send ➤
        </button>
      </form>

      <div class="agri-chat-actions">
        <button type="button" id="speakButton">🔊 Read latest answer</button>
        <button type="button" id="stopSpeakButton">⏹ Stop voice</button>
      </div>

      <p class="agri-chat-note">
        AI-generated farming guidance. Verify important pesticide and
        fertilizer decisions with a local agricultural expert.
      </p>
    </div>
  `;

  const box = el.querySelector("#chatBox");
  const form = el.querySelector("#chatForm");
  const input = el.querySelector("#assistantQuestion");
  const micButton = el.querySelector("#micButton");
  const askButton = el.querySelector("#askButton");
  const voiceStatus = el.querySelector("#voiceStatus");

  let latestAnswer = "";
  let recognition = null;
  let listening = false;

  const language = () => {
    const selected = getLang();
    return selected === "kn" ? "kn-IN" : "en-IN";
  };

  const speak = (message) => {
    if (!("speechSynthesis" in window)) {
      voiceStatus.textContent = "Voice output is not supported in this browser.";
      return;
    }

    if (!message) {
      voiceStatus.textContent = "No answer available to read yet.";
      return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(message);
    utterance.lang = language();
    utterance.rate = 0.95;
    utterance.pitch = 1;

    utterance.onstart = () => {
      voiceStatus.textContent = "🔊 Reading the AI answer...";
    };

    utterance.onend = () => {
      voiceStatus.textContent = "Voice response completed.";
    };

    utterance.onerror = () => {
      voiceStatus.textContent = "Unable to play the voice response.";
    };

    window.speechSynthesis.speak(utterance);
  };

  const load = async () => {
    try {
      const result = await apiRequest("/api/assistant/history");
      const items = (result.conversations || []).slice().reverse();

      box.innerHTML = items.length
        ? items.map((conversation) => `
            <div class="chat-row chat-row-user">
              <div class="chat-msg chat-user">
                ${esc(conversation.user_message)}
              </div>
            </div>
            <div class="chat-row chat-row-bot">
              <div class="chat-bot-avatar">🌱</div>
              <div class="chat-msg chat-bot">
                ${esc(conversation.assistant_reply)}
              </div>
            </div>
          `).join("")
        : `<p class="chat-empty">👋 Ask your first farming question below.</p>`;

      if (items.length) {
        latestAnswer = items[items.length - 1].assistant_reply || "";
      }

      box.scrollTop = box.scrollHeight;
      return items;
    } catch (error) {
      box.innerHTML = `
        <p class="chat-error">
          Unable to load chat history. ${esc(error.message || "")}
        </p>`;
      return [];
    }
  };

  // Browser speech recognition support
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      listening = true;
      micButton.classList.add("listening");
      micButton.textContent = "🔴";
      voiceStatus.textContent = "🎙️ Listening... Speak now.";
    };

    recognition.onresult = (event) => {
      const spokenText = event.results[0][0].transcript;
      input.value = spokenText;
      input.focus();
      voiceStatus.textContent = "Speech captured. Press Send to ask.";
    };

    recognition.onerror = (event) => {
      voiceStatus.textContent =
        event.error === "not-allowed"
          ? "Microphone permission denied. Allow microphone access in your browser."
          : "Voice recognition error: " + event.error;
    };

    recognition.onend = () => {
      listening = false;
      micButton.classList.remove("listening");
      micButton.textContent = "🎙️";
    };
  } else {
    micButton.disabled = true;
    micButton.title = "Speech recognition is not supported in this browser.";
    voiceStatus.textContent =
      "Microphone input is not supported in this browser. You can still type questions.";
  }

  micButton.addEventListener("click", () => {
    if (!recognition) {
      voiceStatus.textContent = "Try a browser that supports speech recognition.";
      return;
    }

    if (listening) {
      recognition.stop();
      return;
    }

    recognition.lang = language();

    try {
      recognition.start();
    } catch (error) {
      voiceStatus.textContent = "Please wait and try the microphone again.";
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = input.value.trim();
    if (!question) return;

    askButton.disabled = true;
    input.disabled = true;
    askButton.textContent = "Thinking...";

    box.insertAdjacentHTML("beforeend", `
      <div class="chat-row chat-row-user">
        <div class="chat-msg chat-user">${esc(question)}</div>
      </div>
      <div class="chat-thinking" id="chatThinking">
        🌱 Agri AI is preparing an answer...
      </div>
    `);

    box.scrollTop = box.scrollHeight;
    input.value = "";

    try {
      await apiRequest("/api/assistant/chat", {
        method: "POST",
        body: {
          question,
          language: getLang()
        }
      });

      const items = await load();
      const last = items[items.length - 1];

      if (last) {
        latestAnswer = last.assistant_reply || "";
      }

      voiceStatus.textContent = "Your answer is ready. Press Read latest answer to hear it.";
    } catch (error) {
      el.querySelector("#chatThinking")?.remove();

      box.insertAdjacentHTML("beforeend", `
        <div class="chat-error">
          Unable to get an answer: ${esc(error.message || "Please try again.")}
        </div>
      `);

      box.scrollTop = box.scrollHeight;
    } finally {
      askButton.disabled = false;
      input.disabled = false;
      askButton.textContent = "Send ➤";
      input.focus();
    }
  });

  el.querySelector("#speakButton").addEventListener("click", () => {
    speak(latestAnswer);
  });

  el.querySelector("#stopSpeakButton").addEventListener("click", () => {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    voiceStatus.textContent = "Voice playback stopped.";
  });

  await load();
}




async function renderProfitModal(el) {
  el.innerHTML = `
    <style>
      .profit-dashboard {
        color: #eafff3;
        font-family: Inter, Arial, sans-serif;
        padding: 10px;
      }

      .profit-hero {
        padding: 26px;
        border-radius: 20px;
        background: linear-gradient(135deg,#073b2b,#087653);
        border: 1px solid #24d99a;
        margin-bottom: 22px;
        box-shadow: 0 8px 30px rgba(0,255,150,.10);
      }

      .profit-eyebrow {
        color: #69f5bb;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
      }

      .profit-hero h2 {
        font-size: clamp(23px,4vw,32px);
        margin: 12px 0 8px;
        color: #fff;
      }

      .profit-hero p {
        color: #b8e9d2;
        font-size: 13px;
        line-height: 1.6;
        margin: 0;
      }

      .profit-stats {
        display: grid;
        grid-template-columns: repeat(3,minmax(0,1fr));
        gap: 12px;
        margin-bottom: 24px;
      }

      .profit-stat {
        padding: 19px 14px;
        background: linear-gradient(145deg,#103b2d,#09291f);
        border: 1px solid rgba(63,232,164,.25);
        border-radius: 16px;
        min-width: 0;
      }

      .profit-stat span {
        display: block;
        color: #a5d8bd;
        font-size: 12px;
        margin-bottom: 12px;
      }

      .profit-stat strong {
        display: block;
        font-size: clamp(17px,3vw,24px);
        color: #fff;
        overflow-wrap: anywhere;
      }

      .profit-stat small {
        display: block;
        margin-top: 7px;
        color: #83bba0;
        font-size: 11px;
      }

      .profit-positive { color: #46f5a5 !important; }
      .profit-negative { color: #ff8585 !important; }

      .profit-section {
        padding: 21px;
        margin-bottom: 18px;
        border-radius: 17px;
        background: #0c2d22;
        border: 1px solid rgba(63,232,164,.23);
      }

      .profit-section h3 {
        margin: 0 0 7px;
        color: #fff;
        font-size: 19px;
      }

      .profit-section > p {
        margin: 0 0 20px;
        font-size: 12px;
        color: #9bcab0;
      }

      .profit-grid {
        display: grid;
        grid-template-columns: repeat(2,minmax(0,1fr));
        gap: 16px;
      }

      .profit-field {
        min-width: 0;
      }

      .profit-field label {
        display: block;
        color: #80efb9;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 8px;
      }

      .profit-field input,
      .profit-field select {
        box-sizing: border-box;
        width: 100%;
        min-height: 45px;
        padding: 12px;
        border-radius: 10px;
        outline: none;
        color: #fff;
        background: #09251b;
        border: 1px solid #267b59;
        font-size: 13px;
      }

      .profit-field input:focus,
      .profit-field select:focus {
        border-color: #40efa9;
        box-shadow: 0 0 0 3px rgba(64,239,169,.12);
      }

      .profit-field select option {
        background: #103b2d;
        color: white;
      }

      .profit-btn {
        width: 100%;
        min-height: 46px;
        border: 0;
        border-radius: 11px;
        margin-top: 19px;
        background: linear-gradient(100deg,#08b981,#28e6a1);
        color: #032a1c;
        font-weight: 800;
        font-size: 13px;
        cursor: pointer;
        transition: .2s;
      }

      .profit-btn:hover {
        filter: brightness(1.08);
        transform: translateY(-1px);
      }

      .profit-btn:disabled {
        opacity: .6;
        cursor: wait;
        transform: none;
      }

      .profit-message {
        margin-top: 15px;
        padding: 12px;
        border-radius: 10px;
        font-size: 13px;
        line-height: 1.5;
      }

      .profit-success {
        background: rgba(20,184,115,.12);
        border: 1px solid #1a9b68;
        color: #8fffc3;
      }

      .profit-error {
        background: rgba(239,68,68,.12);
        border: 1px solid #dc6868;
        color: #ffaaaa;
      }

      .profit-footer {
        text-align: center;
        color: #77aa91;
        font-size: 11px;
        padding: 12px;
      }

      @media(max-width:600px) {
        .profit-stats { grid-template-columns: 1fr; }
        .profit-grid { grid-template-columns: 1fr; }
        .profit-section { padding: 15px; }
        .profit-hero { padding: 20px; }
      }
    </style>

    <div class="profit-dashboard">

      <div class="profit-hero">
        <span class="profit-eyebrow">
          AGRI BY TECH-AI • FINANCIAL MANAGEMENT
        </span>
        <h2>💰 Farm Profit Calculator</h2>
        <p>
          Track farming expenses, record harvest sales
          and monitor your agricultural business performance.
        </p>
      </div>

      <div id="profitStats" class="profit-stats">
        <div class="profit-stat">
          <span>💸 Total Expenses</span>
          <strong>Loading...</strong>
        </div>
        <div class="profit-stat">
          <span>💰 Total Revenue</span>
          <strong>Loading...</strong>
        </div>
        <div class="profit-stat">
          <span>📈 Net Profit</span>
          <strong>Loading...</strong>
        </div>
      </div>

      <section class="profit-section">
        <h3>💸 Record Farm Expense</h3>
        <p>Enter the money spent on your agricultural activities.</p>

        <form id="expForm">
          <div class="profit-grid">

            <div class="profit-field">
              <label>📂 Expense Category</label>
              <select name="category" required>
                <option value="seeds">Seeds</option>
                <option value="fertilizers">Fertilizers</option>
                <option value="labour">Labour</option>
                <option value="irrigation">Irrigation</option>
              </select>
            </div>

            <div class="profit-field">
              <label>💵 Amount (₹)</label>
              <input type="number"
                name="amount_inr"
                min="0.01"
                step="0.01"
                placeholder="Enter expense amount"
                required />
            </div>

          </div>

          <button type="submit" class="profit-btn">
            ＋ Add Farm Expense
          </button>
        </form>
        <div id="expenseMessage" aria-live="polite"></div>
      </section>

      <section class="profit-section">
        <h3>🌾 Record Harvest Sale</h3>
        <p>Enter the quantity harvested and selling price.</p>

        <form id="harvForm">
          <div class="profit-grid">

            <div class="profit-field">
              <label>🌱 Harvest Crop</label>
              <input name="crop_name"
                maxlength="100"
                placeholder="e.g. Maize"
                required />
            </div>

            <div class="profit-field">
              <label>⚖️ Quantity (Quintals)</label>
              <input type="number"
                name="quantity_quintals"
                min="0.01"
                step="0.01"
                placeholder="Enter quantity"
                required />
            </div>

            <div class="profit-field" style="grid-column:1/-1">
              <label>💰 Selling Price / Quintal (₹)</label>
              <input type="number"
                name="selling_price_per_quintal"
                min="0.01"
                step="0.01"
                placeholder="Enter selling price"
                required />
            </div>

          </div>

          <button type="submit" class="profit-btn">
            ＋ Add Harvest Sale
          </button>
        </form>
        <div id="harvestMessage" aria-live="polite"></div>
      </section>

      <div class="profit-footer">
        🌿 AGri by tech-AI • Smart Farm Financial Management
      </div>

    </div>
  `;

  const stats = el.querySelector("#profitStats");
  const expForm = el.querySelector("#expForm");
  const harvForm = el.querySelector("#harvForm");
  const expenseMessage = el.querySelector("#expenseMessage");
  const harvestMessage = el.querySelector("#harvestMessage");

  const formatMoney = value =>
    "₹" + (Number(value) || 0).toLocaleString("en-IN", {
      maximumFractionDigits: 2
    });

  const showMessage = (target, message, success) => {
    target.className = "profit-message " +
      (success ? "profit-success" : "profit-error");
    target.textContent = message;
  };

  const load = async () => {
    stats.innerHTML = `
      <div class="profit-stat"><span>💸 Total Expenses</span><strong>Loading...</strong></div>
      <div class="profit-stat"><span>💰 Total Revenue</span><strong>Loading...</strong></div>
      <div class="profit-stat"><span>📈 Net Profit</span><strong>Loading...</strong></div>
    `;

    try {
      const sum = await apiRequest("/api/profit/summary");

      const expenses = Number(sum.total_expenses_inr) || 0;
      const revenue = Number(sum.gross_revenue_inr) || 0;
      const profit = Number(sum.net_profit_inr) || 0;

      stats.innerHTML = `
        <div class="profit-stat">
          <span>💸 Total Expenses</span>
          <strong>${formatMoney(expenses)}</strong>
          <small>Money spent on farming</small>
        </div>

        <div class="profit-stat">
          <span>💰 Total Revenue</span>
          <strong>${formatMoney(revenue)}</strong>
          <small>Income from harvest sales</small>
        </div>

        <div class="profit-stat">
          <span>📈 Net Profit</span>
          <strong class="${profit >= 0 ? "profit-positive" : "profit-negative"}">
            ${formatMoney(profit)}
          </strong>
          <small>${profit >= 0 ? "Business is profitable" : "Current financial loss"}</small>
        </div>
      `;
    } catch (error) {
      stats.innerHTML = `
        <div class="profit-message profit-error" style="grid-column:1/-1">
          Unable to load profit summary: ${esc(error.message || "Please try again.")}
        </div>
      `;
    }
  };

  expForm.addEventListener("submit", async event => {
    event.preventDefault();

    const button = expForm.querySelector("button");
    const data = Object.fromEntries(new FormData(expForm).entries());

    data.amount_inr = Number(data.amount_inr);

    if (!Number.isFinite(data.amount_inr) || data.amount_inr <= 0) {
      showMessage(expenseMessage, "Enter a valid expense amount.", false);
      return;
    }

    button.disabled = true;
    button.textContent = "⏳ Saving Expense...";

    try {
      data.expense_date = new Date().toISOString().slice(0, 10);

      await apiRequest("/api/expenses", {
        method: "POST",
        body: data
      });

      expForm.reset();
      showMessage(expenseMessage, "✓ Expense recorded successfully!", true);

      await load();

    } catch (error) {
      showMessage(
        expenseMessage,
        error.message || "Unable to save expense.",
        false
      );
    } finally {
      button.disabled = false;
      button.textContent = "＋ Add Farm Expense";
    }
  });

  harvForm.addEventListener("submit", async event => {
    event.preventDefault();

    const button = harvForm.querySelector("button");
    const data = Object.fromEntries(new FormData(harvForm).entries());

    data.crop_name = data.crop_name.trim();
    data.quantity_quintals = Number(data.quantity_quintals);
    data.selling_price_per_quintal =
      Number(data.selling_price_per_quintal);

    if (
      !data.crop_name ||
      !Number.isFinite(data.quantity_quintals) ||
      data.quantity_quintals <= 0 ||
      !Number.isFinite(data.selling_price_per_quintal) ||
      data.selling_price_per_quintal <= 0
    ) {
      showMessage(harvestMessage, "Please enter valid harvest details.", false);
      return;
    }

    button.disabled = true;
    button.textContent = "⏳ Saving Harvest Sale...";

    try {
      data.harvest_date = new Date().toISOString().slice(0, 10);

      await apiRequest("/api/harvests", {
        method: "POST",
        body: data
      });

      harvForm.reset();
      showMessage(harvestMessage, "✓ Harvest sale recorded successfully!", true);

      await load();

    } catch (error) {
      showMessage(
        harvestMessage,
        error.message || "Unable to save harvest sale.",
        false
      );
    } finally {
      button.disabled = false;
      button.textContent = "＋ Add Harvest Sale";
    }
  });

  await load();
}



async function renderHistoryModal(el) {
  el.innerHTML = `
    <div class="history-header">
      <div>
        <h2>🕒 Analysis History</h2>
        <p>Your previous farming reports and AI analysis results</p>
      </div>
      <button id="refreshHistory">↻ Refresh</button>
    </div>

    <div class="history-stats" id="historyStats">
      <div class="history-stat">🌿 <strong>--</strong><span>Disease Scans</span></div>
      <div class="history-stat">🌾 <strong>--</strong><span>Crop Recommendations</span></div>
      <div class="history-stat">🧪 <strong>--</strong><span>Soil Reports</span></div>
      <div class="history-stat">💧 <strong>--</strong><span>Irrigation Plans</span></div>
    </div>

    <div class="history-controls">
      <input id="historySearch" type="search"
        placeholder="Search your reports..." />
      <select id="historyFilter">
        <option value="all">All Reports</option>
        <option value="disease_scans">Disease Scans</option>
        <option value="crop_recommendations">Crop Recommendations</option>
        <option value="soil_reports">Soil Reports</option>
        <option value="irrigation_plans">Irrigation Plans</option>
      </select>
    </div>

    <div id="historyList" class="history-list">
      <p>Loading your history...</p>
    </div>
  `;

  const list = el.querySelector("#historyList");
  const stats = el.querySelector("#historyStats");
  const search = el.querySelector("#historySearch");
  const filter = el.querySelector("#historyFilter");

  let historyData = {};

  const categories = {
    disease_scans: "🌿 Disease Scan",
    crop_recommendations: "🌾 Crop Recommendation",
    soil_reports: "🧪 Soil Report",
    irrigation_plans: "💧 Irrigation Plan"
  };

  function getDate(record) {
    const value = record.created_at || record.date ||
      record.created_on || record.analysis_date;

    if (!value) return "Date unavailable";

    const date = new Date(value);
    return Number.isNaN(date.getTime())
      ? esc(value)
      : date.toLocaleString();
  }

  function getDetails(record) {
    return Object.entries(record)
      .filter(([key, value]) =>
        !["id", "user_id", "created_at", "created_on",
          "date", "analysis_date"].includes(key) &&
        value !== null &&
        value !== undefined &&
        typeof value !== "object"
      )
      .slice(0, 8)
      .map(([key, value]) => `
        <div class="history-detail">
          <span>${esc(key.replaceAll("_", " "))}</span>
          <strong>${esc(value)}</strong>
        </div>
      `).join("");
  }

  function renderRecords() {
    const query = search.value.trim().toLowerCase();
    const selected = filter.value;

    const records = Object.entries(categories).flatMap(([key, label]) => {
      if (selected !== "all" && selected !== key) return [];

      return (Array.isArray(historyData[key]) ? historyData[key] : [])
        .map(record => ({ record, label, key }));
    });

    const filtered = records.filter(item =>
      JSON.stringify(item.record).toLowerCase().includes(query)
    );

    if (!filtered.length) {
      list.innerHTML = `
        <div class="history-empty">
          <div>📂</div>
          <h3>No reports found</h3>
          <p>Your saved analysis records will appear here.</p>
        </div>
      `;
      return;
    }

    list.innerHTML = filtered.map(({ record, label }) => `
      <article class="history-card">
        <div class="history-card-top">
          <strong>${label}</strong>
          <span>${getDate(record)}</span>
        </div>
        <div class="history-details">
          ${getDetails(record) || "<p>Report details unavailable.</p>"}
        </div>
      </article>
    `).join("");
  }

  async function loadHistory() {
    list.innerHTML = "<p>Loading your saved reports...</p>";

    try {
      const res = await apiRequest("/api/history");

      historyData = {
        disease_scans: res.disease_scans || [],
        crop_recommendations: res.crop_recommendations || [],
        soil_reports: res.soil_reports || [],
        irrigation_plans: res.irrigation_plans || []
      };

      const counts = Object.values(historyData).map(items => items.length);

      stats.innerHTML = [
        ["🌿", counts[0], "Disease Scans"],
        ["🌾", counts[1], "Crop Recommendations"],
        ["🧪", counts[2], "Soil Reports"],
        ["💧", counts[3], "Irrigation Plans"]
      ].map(([icon, count, label]) => `
        <div class="history-stat">
          ${icon} <strong>${count}</strong>
          <span>${label}</span>
        </div>
      `).join("");

      renderRecords();
    } catch (error) {
      list.innerHTML = `
        <div class="history-empty">
          <h3>Unable to load history</h3>
          <p>${esc(error.message || "Please try again.")}</p>
          <button id="retryHistory">Try Again</button>
        </div>
      `;

      el.querySelector("#retryHistory")
        ?.addEventListener("click", loadHistory);
    }
  }

  search.addEventListener("input", renderRecords);
  filter.addEventListener("change", renderRecords);
  el.querySelector("#refreshHistory")
    .addEventListener("click", loadHistory);

  await loadHistory();
}



async function renderProfileModal(el) {
  el.innerHTML = `
    <div class="profile-loading">Loading farmer profile...</div>
  `;

  try {
    const res = await apiRequest("/api/auth/me");
    const u = res.user || {};
    const p = res.profile || {};

    const name = u.full_name || "";
    const district = p.district || "";
    const email = u.email || "Not available";
    const initial = (name.trim()[0] || "F").toUpperCase();

    const completion = [name, district].filter(Boolean).length * 50;

    el.innerHTML = `
      <div class="farmer-profile">

        <div class="profile-heading">
          <div class="profile-avatar">${esc(initial)}</div>
          <div>
            <h2>👨‍🌾 Farmer Profile</h2>
            <p>Manage your personal farming information</p>
          </div>
        </div>

        <div class="profile-welcome">
          <h3>Welcome, ${esc(name || "Farmer")}!</h3>
          <p>Your profile helps us organize your farming activities.</p>
        </div>

        <div class="profile-progress">
          <div class="profile-progress-heading">
            <span>Profile Completion</span>
            <strong>${completion}%</strong>
          </div>
          <div class="profile-progress-track">
            <div style="width:${completion}%"></div>
          </div>
        </div>

        <form id="profForm" class="crop-form profile-form">

          <div>
            <label>Full Name</label>
            <input
              name="full_name"
              value="${esc(name)}"
              placeholder="Enter your full name"
              maxlength="100"
              required
            />
          </div>

          <div>
            <label>Email Address</label>
            <input
              value="${esc(email)}"
              readonly
              class="profile-readonly"
            />
            <small>Email address cannot be edited here.</small>
          </div>

          <div>
            <label>District</label>
            <input
              name="district"
              value="${esc(district)}"
              placeholder="Enter your district"
              maxlength="100"
            />
          </div>

          <div class="profile-actions">
            <button type="submit" id="saveProfileBtn">
              💾 Save Changes
            </button>
          </div>

          <p id="profileMessage" role="status"></p>
        </form>
      </div>
    `;

    document.getElementById("profForm").addEventListener("submit", async (e) => {
      e.preventDefault();

      const form = e.currentTarget;
      const button = document.getElementById("saveProfileBtn");
      const message = document.getElementById("profileMessage");

      const updated = Object.fromEntries(
        new FormData(form).entries()
      );

      updated.full_name = updated.full_name.trim();
      updated.district = updated.district.trim();

      if (!updated.full_name) {
        message.textContent = "Please enter your full name.";
        return;
      }

      button.disabled = true;
      button.textContent = "Saving...";
      message.textContent = "";

      try {
        const result = await apiRequest("/api/auth/profile", {
          method: "PUT",
          body: updated
        });

        if (result.user) {
          setStoredUser(result.user);
        }

        message.textContent = "✅ Profile updated successfully!";
        button.textContent = "✓ Saved";

        setTimeout(() => {
          closeModal();
          renderPage();
        }, 900);

      } catch (error) {
        message.textContent = "❌ " + (error.message || "Unable to save profile.");
        button.disabled = false;
        button.textContent = "💾 Save Changes";
      }
    });

  } catch (error) {
    el.innerHTML = `
      <div class="profile-error">
        <h2>Unable to load profile</h2>
        <p>${esc(error.message || "Please try again.")}</p>
        <button onclick="location.reload()">Retry</button>
      </div>
    `;
  }
}


async function renderDashboardModal(el) {
  el.innerHTML = `<p>Loading your farm dashboard...</p>`;

  try {
    const s = await apiRequest("/api/dashboard/summary");

    const farms = Number(s.farms_count || 0);
    const fields = Number(s.fields_count || 0);
    const area = Number(s.total_field_area_acres || 0);
    const tasks = Number(s.pending_tasks || 0);
    const profit = Number(s.net_profit_inr || 0);

    const money = value =>
      "₹" + Number(value).toLocaleString("en-IN", {
        maximumFractionDigits: 2
      });

    el.innerHTML = `
      <div class="farm-dashboard">

        <div class="farm-dashboard-heading">
          <div>
            <h2>🚜 Farm Summary</h2>
            <p>Your farming activities at a glance</p>
          </div>
          <span class="farm-live-status">● Dashboard</span>
        </div>

        <div class="farm-summary-grid">

          <div class="farm-summary-card">
            <div class="farm-card-icon">🌾</div>
            <span>Total Farms</span>
            <strong>${farms}</strong>
            <small>Registered farms</small>
          </div>

          <div class="farm-summary-card">
            <div class="farm-card-icon">🌱</div>
            <span>Total Fields</span>
            <strong>${fields}</strong>
            <small>${area.toFixed(2)} acres total area</small>
          </div>

          <div class="farm-summary-card">
            <div class="farm-card-icon">📋</div>
            <span>Pending Tasks</span>
            <strong>${tasks}</strong>
            <small>Tasks awaiting completion</small>
          </div>

          <div class="farm-summary-card">
            <div class="farm-card-icon">💰</div>
            <span>Net Profit / Loss</span>
            <strong class="${profit >= 0 ? "profit-positive" : "profit-negative"}">
              ${money(profit)}
            </strong>
            <small>Based on recorded expenses and harvests</small>
          </div>

        </div>

        <div class="farm-finance-panel">
          <h3>💹 Financial Overview</h3>
          <p>
            This dashboard uses your recorded farming expenses
            and harvest sales to calculate your financial position.
          </p>
          <div class="farm-finance-value">
            ${money(profit)}
          </div>
          <small>Current net profit / loss</small>
        </div>

        <div class="farm-dashboard-footer">
          <h3>🌿 Manage Your Farm</h3>
          <p>Keep your farm information and activities up to date.</p>
          <div class="farm-dashboard-actions">
            <button data-farm-action="farms">🏡 Manage Farms</button>
            <button data-farm-action="fields">🌱 Manage Fields</button>
            <button data-farm-action="tasks">📋 Manage Tasks</button>
            <button data-farm-action="profit">💰 View Profit</button>
          </div>
        </div>

      </div>
    `;

    // Navigation buttons use the existing tool-opening function.
    el.querySelectorAll("[data-farm-action]").forEach(button => {
      button.addEventListener("click", () => {
        const action = button.dataset.farmAction;

        const toolMap = {
          farms: "farms",
          fields: "fields",
          tasks: "tasks",
          profit: "profit"
        };

        if (typeof openTool === "function") {
          closeModal();
          openTool(toolMap[action]);
        }
      });
    });

  } catch (error) {
    el.innerHTML = `
      <div class="farm-dashboard-error">
        <h2>Unable to load Farm Summary</h2>
        <p>${esc(error.message || "Please try again.")}</p>
        <button id="retryFarmDashboard">↻ Try Again</button>
      </div>
    `;

    el.querySelector("#retryFarmDashboard")
      ?.addEventListener("click", () => renderDashboardModal(el));
  }
}


if (isAuthed()) {
  renderPage();
} else {
  appEl.innerHTML = `
    <div class="tool-modal" id="loginFirstModal"
         style="display:flex; position:fixed; inset:0; z-index:99999;">
      <div class="modal-content">
        <div id="loginFirstBody"></div>
      </div>
    </div>
  `;

  renderAuthModal(
    document.getElementById("loginFirstBody"),
    null
  );
}