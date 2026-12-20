import io
import json
from typing import Any
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


def generate_disease_report_pdf(scan_row: dict[str, Any], farmer_name: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    y = height - 25 * mm
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, y, "Agri by tech-AI — Plant Disease Diagnosis Report")
    y -= 8 * mm

    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, y, f"Farmer: {farmer_name}    |    Scan ID: #{scan_row['id']}    |    Date: {scan_row['created_at']}")
    y -= 10 * mm

    c.line(20 * mm, y, width - 20 * mm, y)
    y -= 10 * mm

    c.setFont("Helvetica-Bold", 12)
    c.drawString(20 * mm, y, f"Model Status: {scan_row['model_status']}")
    y -= 7 * mm

    if scan_row.get("predicted_class"):
        c.drawString(20 * mm, y, f"Primary Prediction: {scan_row['predicted_class']}")
        y -= 7 * mm
        conf_pct = round((scan_row.get("confidence") or 0) * 100, 1)
        c.setFont("Helvetica", 11)
        c.drawString(20 * mm, y, f"Confidence: {conf_pct}%   |   Classification: {'Healthy' if scan_row.get('is_healthy') else 'Diseased'}")
        y -= 10 * mm

    top_preds = []
    if scan_row.get("top_predictions_json"):
        try:
            top_preds = json.loads(scan_row["top_predictions_json"])
        except Exception:
            top_preds = []

    if top_preds:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(20 * mm, y, "Top Predictions:")
        y -= 6 * mm
        c.setFont("Helvetica", 10)
        for p in top_preds:
            c.drawString(24 * mm, y, f"- {p.get('display_label')}: {round(p.get('confidence', 0) * 100, 1)}%")
            y -= 5.5 * mm
        y -= 4 * mm

    if scan_row.get("summary_en"):
        c.setFont("Helvetica-Bold", 11)
        c.drawString(20 * mm, y, "Agronomic Guidance (English):")
        y -= 6 * mm
        c.setFont("Helvetica", 10)
        for line in _wrap_text(scan_row["summary_en"], 90):
            c.drawString(20 * mm, y, line)
            y -= 5 * mm
        y -= 6 * mm

    c.setFont("Helvetica-Oblique", 9)
    c.drawString(20 * mm, 20 * mm, "Disclaimer: AI predictions are decision support only. Consult your local KVK/agricultural officer before chemical application.")
    c.showPage()
    c.save()
    return buf.getvalue()


def _wrap_text(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines, cur = [], []
    for w in words:
        if sum(len(x) + 1 for x in cur) + len(w) > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines
