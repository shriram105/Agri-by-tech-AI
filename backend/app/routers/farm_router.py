from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from ..auth import get_current_user
from ..database import db_session

router = APIRouter(prefix="/api", tags=["Farm Management"])


class FarmCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    location: str = Field(..., min_length=2, max_length=150)
    state: str = "Karnataka"
    district: str = "Davangere"
    total_area_acres: float = Field(..., gt=0, le=10000)
    soil_type: str = "Red Loam"
    irrigation_source: str = "Rainfed"
    notes: Optional[str] = None


class FieldCreate(BaseModel):
    farm_id: int
    name: str = Field(..., min_length=1, max_length=120)
    area_acres: float = Field(..., gt=0, le=5000)
    soil_type: str = "Loamy"
    current_crop: Optional[str] = None
    sowing_date: Optional[str] = None
    expected_harvest_date: Optional[str] = None
    irrigation_method: str = "Drip"


class ActivityCreate(BaseModel):
    farm_id: Optional[int] = None
    field_id: Optional[int] = None
    title: str = Field(..., min_length=2, max_length=150)
    activity_type: str = "general"
    scheduled_date: str
    notes: Optional[str] = None


class ActivityUpdate(BaseModel):
    status: str = Field(..., pattern="^(pending|in_progress|completed)$")


@router.get("/dashboard/summary")
def dashboard_summary(current_user: dict = Depends(get_current_user)):
    uid = current_user["id"]
    with db_session() as conn:
        farms_count = conn.execute("SELECT COUNT(*) FROM farms WHERE user_id = ?", (uid,)).fetchone()[0]
        fields_row = conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(SUM(area_acres), 0) AS area FROM fields WHERE user_id = ?", (uid,)
        ).fetchone()
        pending_tasks = conn.execute(
            "SELECT COUNT(*) FROM farm_activities WHERE user_id = ? AND status != 'completed'", (uid,)
        ).fetchone()[0]
        scans_count = conn.execute("SELECT COUNT(*) FROM disease_scans WHERE user_id = ?", (uid,)).fetchone()[0]
        exp_total = conn.execute("SELECT COALESCE(SUM(amount_inr), 0) FROM expenses WHERE user_id = ?", (uid,)).fetchone()[0]
        rev_total = conn.execute("SELECT COALESCE(SUM(total_revenue_inr), 0) FROM harvest_records WHERE user_id = ?", (uid,)).fetchone()[0]
        recent_activities = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM farm_activities WHERE user_id = ? ORDER BY scheduled_date ASC LIMIT 5", (uid,)
            ).fetchall()
        ]
    return {
        "farms_count": farms_count,
        "fields_count": fields_row["cnt"],
        "total_field_area_acres": round(float(fields_row["area"]), 2),
        "pending_tasks": pending_tasks,
        "disease_scans_count": scans_count,
        "total_expenses_inr": round(float(exp_total), 2),
        "total_revenue_inr": round(float(rev_total), 2),
        "net_profit_inr": round(float(rev_total) - float(exp_total), 2),
        "recent_activities": recent_activities,
    }


@router.get("/farms")
def list_farms(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM farms WHERE user_id = ? ORDER BY created_at DESC", (current_user["id"],)
        ).fetchall()
    return {"farms": [dict(r) for r in rows]}


@router.post("/farms", status_code=status.HTTP_201_CREATED)
def create_farm(body: FarmCreate, current_user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO farms (user_id, name, location, state, district, total_area_acres, soil_type, irrigation_source, notes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.name.strip(),
                body.location.strip(),
                body.state.strip(),
                body.district.strip(),
                body.total_area_acres,
                body.soil_type,
                body.irrigation_source,
                body.notes,
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM farms WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"farm": dict(row)}


@router.delete("/farms/{farm_id}")
def delete_farm(farm_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM farms WHERE id = ? AND user_id = ?", (farm_id, current_user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Farm not found.")
    return {"deleted": True}


@router.get("/fields")
def list_fields(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT f.*, fm.name AS farm_name
            FROM fields f
            JOIN farms fm ON fm.id = f.farm_id
            WHERE f.user_id = ?
            ORDER BY f.created_at DESC
            """,
            (current_user["id"],),
        ).fetchall()
    return {"fields": [dict(r) for r in rows]}


@router.post("/fields", status_code=status.HTTP_201_CREATED)
def create_field(body: FieldCreate, current_user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        farm = conn.execute(
            "SELECT id FROM farms WHERE id = ? AND user_id = ?", (body.farm_id, current_user["id"])
        ).fetchone()
        if not farm:
            raise HTTPException(status_code=404, detail="Parent farm not found.")
        cur = conn.execute(
            """
            INSERT INTO fields (farm_id, user_id, name, area_acres, soil_type, current_crop, sowing_date, expected_harvest_date, irrigation_method, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                body.farm_id,
                current_user["id"],
                body.name.strip(),
                body.area_acres,
                body.soil_type,
                body.current_crop,
                body.sowing_date,
                body.expected_harvest_date,
                body.irrigation_method,
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM fields WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"field": dict(row)}


@router.delete("/fields/{field_id}")
def delete_field(field_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM fields WHERE id = ? AND user_id = ?", (field_id, current_user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Field not found.")
    return {"deleted": True}


@router.get("/activities")
def list_activities(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM farm_activities WHERE user_id = ? ORDER BY scheduled_date ASC", (current_user["id"],)
        ).fetchall()
    return {"activities": [dict(r) for r in rows]}


@router.post("/activities", status_code=status.HTTP_201_CREATED)
def create_activity(body: ActivityCreate, current_user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO farm_activities (user_id, farm_id, field_id, title, activity_type, scheduled_date, status, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                current_user["id"],
                body.farm_id,
                body.field_id,
                body.title.strip(),
                body.activity_type,
                body.scheduled_date,
                body.notes,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM farm_activities WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"activity": dict(row)}


@router.patch("/activities/{activity_id}")
def update_activity(activity_id: int, body: ActivityUpdate, current_user: dict = Depends(get_current_user)):
    completed_at = datetime.now(timezone.utc).isoformat() if body.status == "completed" else None
    with db_session() as conn:
        cur = conn.execute(
            "UPDATE farm_activities SET status = ?, completed_at = ? WHERE id = ? AND user_id = ?",
            (body.status, completed_at, activity_id, current_user["id"]),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Activity not found.")
        row = conn.execute("SELECT * FROM farm_activities WHERE id = ?", (activity_id,)).fetchone()
    return {"activity": dict(row)}


@router.delete("/activities/{activity_id}")
def delete_activity(activity_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM farm_activities WHERE id = ? AND user_id = ?", (activity_id, current_user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Activity not found.")
    return {"deleted": True}
