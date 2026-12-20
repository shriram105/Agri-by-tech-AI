export function getToken() {
  return localStorage.getItem("agri_token") || "";
}

export function setToken(token) {
  if (token) localStorage.setItem("agri_token", token);
  else localStorage.removeItem("agri_token");
}

export function getStoredUser() {
  try {
    return JSON.parse(localStorage.getItem("agri_user") || "null");
  } catch {
    return null;
  }
}

export function setStoredUser(user) {
  if (user) localStorage.setItem("agri_user", JSON.stringify(user));
  else localStorage.removeItem("agri_user");
}

export async function apiRequest(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  if (options.body && !(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.body);
  }

  const resp = await fetch(path, { ...options, headers });
  const contentType = resp.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await resp.json() : await resp.text();

  if (!resp.ok) {
    if (resp.status === 401) {
      setToken("");
      setStoredUser(null);
    }
    const msg = (data && data.detail) || (data && data.message) || `Request failed (${resp.status})`;
    throw new Error(msg);
  }
  return data;
}
function startVoiceAssistant() {
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice recognition is not supported. Please use Google Chrome.");
        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "kn-IN"; // Kannada
    recognition.continuous = false;
    recognition.interimResults = false;

    const status = document.getElementById("voiceStatus");
    const input = document.getElementById("farmingQuestion");

    status.textContent = "🎤 Listening... Speak now.";

    recognition.onresult = function(event) {
        const speech = event.results[0][0].transcript;
        input.value = speech;
        status.textContent = "Voice captured successfully!";

        // Automatically ask the AI
        document.getElementById("askBtn").click();
    };

    recognition.onerror = function(event) {
        status.textContent = "Voice error: " + event.error;
    };

    recognition.onend = function() {
        if (status.textContent.includes("Listening")) {
            status.textContent = "Microphone stopped.";
        }
    };

    recognition.start();
}