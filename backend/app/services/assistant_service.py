from typing import Any
import requests

from ..config import settings
from ..knowledge_base import ASSISTANT_KB


def answer_farming_question(question: str, language: str = "en") -> dict[str, Any]:
    q_clean = question.strip()
    if not q_clean:
        raise ValueError("Question cannot be empty.")

    # If external LLM credentials are configured, call OpenAI-compatible chat completions API
    if settings.LLM_API_KEY and settings.LLM_API_URL:
        try:
            lang_name = "Kannada" if language == "kn" else "English"
            resp = requests.post(
                settings.LLM_API_URL,
                headers={
                    "Authorization": f"Bearer {settings.LLM_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.LLM_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                f"You are an Indian agricultural advisor responding in {lang_name}. "
                                "Distinguish verified agronomic facts from estimates, never prescribe dangerous pesticide dosages, "
                                "and recommend consulting local KVK experts when diagnosis is uncertain."
                            ),
                        },
                        {"role": "user", "content": q_clean},
                    ],
                    "temperature": 0.3,
                },
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()
            reply = data["choices"][0]["message"]["content"]
            return {
                "reply": reply,
                "source_type": "configured_llm",
                "matched_topics": [],
                "notice": "Generated via configured external LLM provider.",
            }
        except Exception as exc:
            # Fall back cleanly to curated knowledge base
            kb_res = _search_curated_kb(q_clean, language)
            kb_res["notice"] = f"External LLM unavailable ({exc}); answered from curated agricultural knowledge base."
            return kb_res

    return _search_curated_kb(q_clean, language)


def _search_curated_kb(question: str, language: str) -> dict[str, Any]:
    q_lower = question.lower()
    scored = []
    for entry in ASSISTANT_KB:
        hits = sum(1 for tag in entry["tags"] if tag in q_lower)
        if hits > 0:
            scored.append((hits, entry))

    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        if language == "kn":
            reply = (
                "ನನ್ನ ಸಂಗ್ರಹಿತ ಕೃಷಿ ಜ್ಞಾನ ಕೋಶದಲ್ಲಿ ಇದಕ್ಕೆ ನೇರ ಹೊಂದಾಣಿಕೆ ಸಿಗಲಿಲ್ಲ (ಬಾಹ್ಯ LLM ಕೀ ಕಾನ್ಫಿಗರ್ ಆಗಿಲ್ಲ). "
                "ನೀವು ಮಣ್ಣಿನ NPK, ನೀರಾವರಿ, ಟೊಮೆಟೊ/ಆಲೂಗಡ್ಡೆ ಅಂಗಮಾರಿ ರೋಗ, ಕರ್ನಾಟಕದ ಮುಂಗಾರು/ಹಿಂಗಾರು ಬೆಳೆಗಳು ಅಥವಾ ಹವಾಮಾನ ಆಧಾರಿತ ಸಿಂಪಡಣೆ ಕುರಿತು ಕೇಳಬಹುದು."
            )
        else:
            reply = (
                "No direct match was found in the curated agricultural knowledge base (and no external LLM API key is configured). "
                "Try asking about soil NPK & pH, smart irrigation timing, early/late blight management, Karnataka Kharif/Rabi crops, "
                "or weather-based spraying and harvesting decisions."
            )
        return {
            "reply": reply,
            "source_type": "curated_knowledge_base",
            "matched_topics": [],
            "notice": "Answered using curated bilingual agricultural knowledge base (LLM_API_KEY not configured).",
        }

    top_entries = [item[1] for item in scored[:2]]
    parts = []
    topics = []
    for entry in top_entries:
        title = entry["title_kn"] if language == "kn" else entry["title_en"]
        ans = entry["answer_kn"] if language == "kn" else entry["answer_en"]
        parts.append(f"{title}\n{ans}")
        topics.append(title)

    return {
        "reply": "\n\n".join(parts),
        "source_type": "curated_knowledge_base",
        "matched_topics": topics,
        "notice": "Answered using curated bilingual agricultural knowledge base (LLM_API_KEY not configured).",
    }
