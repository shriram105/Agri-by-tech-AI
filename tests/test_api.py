import io
import os
import tempfile
import unittest
from pathlib import Path
from PIL import Image

# Use isolated temp DB and upload directory for tests
_tmp_dir = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp_dir.name) / 'test_agri.db'}"
os.environ["UPLOAD_DIR"] = str(Path(_tmp_dir.name) / "uploads")
os.environ["DATA_GOV_API_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402
from backend.app.database import run_migrations  # noqa: E402
from backend.app.main import app  # noqa: E402


class AgriPlatformTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run_migrations()
        cls.client = TestClient(app)

    def _register_and_login(self, email: str, password: str = "FarmerPass123!") -> dict:
        reg = self.client.post(
            "/api/auth/register",
            json={
                "full_name": "Ramesh Farmer",
                "email": email,
                "password": password,
                "preferred_language": "en",
                "state": "Karnataka",
                "district": "Davangere",
            },
        )
        self.assertEqual(reg.status_code, 201, reg.text)
        token = reg.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_01_health_and_frontend_served(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("models", data)

        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("Agri by tech-AI", home.text)

    def test_02_auth_and_ownership_isolation(self):
        # Unauthenticated request must fail
        unauth = self.client.get("/api/farms")
        self.assertEqual(unauth.status_code, 401)

        headers_a = self._register_and_login("farmer_a@example.com")
        headers_b = self._register_and_login("farmer_b@example.com")

        # Duplicate registration fails
        dup = self.client.post(
            "/api/auth/register",
            json={"full_name": "Dup", "email": "farmer_a@example.com", "password": "Password123!"},
        )
        self.assertEqual(dup.status_code, 409)

        # User A creates a farm
        farm_res = self.client.post(
            "/api/farms",
            headers=headers_a,
            json={
                "name": "Davangere Maize Plot",
                "location": "Harihara",
                "state": "Karnataka",
                "district": "Davangere",
                "total_area_acres": 4.5,
                "soil_type": "Red Loam",
            },
        )
        self.assertEqual(farm_res.status_code, 201)
        farm_id = farm_res.json()["farm"]["id"]

        # User B cannot see or delete User A's farm
        b_farms = self.client.get("/api/farms", headers=headers_b).json()["farms"]
        self.assertEqual(len(b_farms), 0)
        del_attempt = self.client.delete(f"/api/farms/{farm_id}", headers=headers_b)
        self.assertEqual(del_attempt.status_code, 404)

    def test_03_fields_activities_and_profit(self):
        headers = self._register_and_login("farmer_ops@example.com")
        farm_id = self.client.post(
            "/api/farms",
            headers=headers,
            json={"name": "Main Farm", "location": "Davangere", "total_area_acres": 5.0},
        ).json()["farm"]["id"]

        field_res = self.client.post(
            "/api/fields",
            headers=headers,
            json={"farm_id": farm_id, "name": "Block A", "area_acres": 2.5, "current_crop": "Maize"},
        )
        self.assertEqual(field_res.status_code, 201)

        act_res = self.client.post(
            "/api/activities",
            headers=headers,
            json={"farm_id": farm_id, "title": "Apply Urea", "activity_type": "fertilizing", "scheduled_date": "2026-12-05"},
        )
        self.assertEqual(act_res.status_code, 201)
        act_id = act_res.json()["activity"]["id"]
        patch_res = self.client.patch(f"/api/activities/{act_id}", headers=headers, json={"status": "completed"})
        self.assertEqual(patch_res.json()["activity"]["status"], "completed")

        self.client.post(
            "/api/expenses",
            headers=headers,
            json={"category": "seeds", "amount_inr": 4000, "expense_date": "2026-12-01", "crop_name": "Maize"},
        )
        self.client.post(
            "/api/harvests",
            headers=headers,
            json={
                "crop_name": "Maize",
                "harvest_date": "2026-12-02",
                "quantity_quintals": 20,
                "selling_price_per_quintal": 2100,
            },
        )
        profit = self.client.get("/api/profit/summary", headers=headers).json()
        self.assertEqual(profit["total_expenses_inr"], 4000.0)
        self.assertEqual(profit["gross_revenue_inr"], 42000.0)
        self.assertEqual(profit["net_profit_inr"], 38000.0)
        self.assertEqual(profit["profit_per_acre_inr"], 7600.0)

    def test_04_disease_upload_validation_and_pdf(self):
        headers = self._register_and_login("farmer_scan@example.com")

        # Invalid file extension rejected
        bad = self.client.post(
            "/api/analyze",
            headers=headers,
            files={"file": ("notes.txt", b"not an image", "text/plain")},
        )
        self.assertEqual(bad.status_code, 400)

        # Valid PNG image succeeds & honestly reports ONNX model unavailable when file is absent
        img_buf = io.BytesIO()
        Image.new("RGB", (224, 224), color=(34, 139, 34)).save(img_buf, format="PNG")
        img_buf.seek(0)
        ok = self.client.post(
            "/api/analyze",
            headers=headers,
            files={"file": ("leaf.png", img_buf.read(), "image/png")},
        )
        self.assertEqual(ok.status_code, 200, ok.text)
        scan_data = ok.json()
        self.assertIn("scan_id", scan_data)

        pdf = self.client.get(f"/api/disease-scans/{scan_data['scan_id']}/report", headers=headers)
        self.assertEqual(pdf.status_code, 200)
        self.assertEqual(pdf.headers["content-type"], "application/pdf")

    def test_05_crop_soil_irrigation_yield_market_assistant(self):
        headers = self._register_and_login("farmer_ai@example.com")

        crop_res = self.client.post(
            "/api/recommend-crop",
            headers=headers,
            json={"nitrogen": 90, "phosphorus": 45, "potassium": 40, "temperature": 26, "humidity": 70, "ph": 6.6, "rainfall": 95},
        )
        self.assertEqual(crop_res.status_code, 200)
        self.assertIn("recommended_crop", crop_res.json())

        soil_res = self.client.post(
            "/api/soil/analyze",
            headers=headers,
            json={"nitrogen": 220, "phosphorus": 18, "potassium": 180, "ph": 6.8, "measurement_source": "laboratory"},
        )
        self.assertEqual(soil_res.status_code, 200)
        self.assertEqual(soil_res.json()["nutrients"]["nitrogen"]["status"], "Low")
        self.assertEqual(soil_res.json()["measurement_source"], "laboratory")

        irr_res = self.client.post(
            "/api/irrigation/calculate",
            headers=headers,
            json={"crop": "Maize", "field_area_acres": 2.0, "soil_type": "Red Loam", "growth_stage": "mid_season", "recent_rainfall_mm": 10},
        )
        self.assertEqual(irr_res.status_code, 200)
        self.assertGreater(irr_res.json()["net_irrigation_req_mm_week"], 0)

        yield_res = self.client.post(
            "/api/yield/estimate",
            headers=headers,
            json={"crop": "Maize", "field_area_acres": 2.0, "location": "Davangere", "season": "Kharif"},
        )
        self.assertEqual(yield_res.status_code, 200)
        self.assertFalse(yield_res.json()["ml_model_used"])

        market_res = self.client.get("/api/market-prices?state=Karnataka", headers=headers)
        self.assertEqual(market_res.status_code, 200)
        self.assertEqual(market_res.json()["status"], "api_key_missing")

        ast_kn = self.client.post(
            "/api/assistant/chat",
            headers=headers,
            json={"question": "ಮಣ್ಣಿನ NPK ಮತ್ತು pH ಬಗ್ಗೆ ತಿಳಿಸಿ", "language": "kn"},
        )
        self.assertEqual(ast_kn.status_code, 200)
        self.assertEqual(ast_kn.json()["source_type"], "curated_knowledge_base")

        pw_res = self.client.post(
            "/api/pest-weed/analyze",
            headers=headers,
            files={"file": ("pest.png", b"dummy", "image/png")},
            data={"detection_type": "pest"},
        )
        self.assertEqual(pw_res.status_code, 200)
        self.assertFalse(pw_res.json()["available"])


if __name__ == "__main__":
    unittest.main()
