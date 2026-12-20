from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from ..auth import get_current_user
from ..database import db_session

router = APIRouter(prefix="/api", tags=["Expenses & Profit"])

VALID_EXPENSE_CATEGORIES = {
    "land_preparation",
    "seeds",
    "fertilizers",
    "pesticides",
    "irrigation",
    "labour",
    "equipment",
    "other",
}


class ExpenseCreate(BaseModel):
    farm_id: Optional[int] = None
    field_id: Optional[int] = None
    crop_name: Optional[str] = Field(None, max_length=80)
    category: str
    amount_inr: float = Field(..., gt=0, le=100_000_000)
    expense_date: str
    description: Optional[str] = Field(None, max_length=250)


class HarvestCreate(BaseModel):
    farm_id: Optional[int] = None
    field_id: Optional[int] = None
    crop_name: str = Field(..., min_length=2, max_length=80)
    harvest_date: str
    quantity_quintals: float = Field(..., gt=0, le=100_000)
    selling_price_per_quintal: float = Field(..., gt=0, le=1_000_000)
    buyer_or_market: Optional[str] = Field(None, max_length=120)
    notes: Optional[str] = Field(None, max_length=250)


@router.get("/expenses")
def list_expenses(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE user_id = ? ORDER BY expense_date DESC, id DESC",
            (current_user["id"],),
        ).fetchall()
    return {"expenses": [dict(r) for r in rows]}


@router.post("/expenses", status_code=status.HTTP_201_CREATED)
def create_expense(body: ExpenseCreate, current_user: dict = Depends(get_current_user)):
    cat = body.category.strip().lower()
    if cat not in VALID_EXPENSE_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Choose from: {', '.join(sorted(VALID_EXPENSE_CATEGORIES))}",
        )
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO expenses (user_id, farm_id, field_id, crop_name, category, amount_inr, expense_date, description, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.farm_id,
                body.field_id,
                body.crop_name,
                cat,
                body.amount_inr,
                body.expense_date,
                body.description,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"expense": dict(row)}


@router.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (expense_id, current_user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Expense record not found.")
    return {"deleted": True}


@router.get("/harvests")
def list_harvests(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM harvest_records WHERE user_id = ? ORDER BY harvest_date DESC, id DESC",
            (current_user["id"],),
        ).fetchall()
    return {"harvests": [dict(r) for r in rows]}


@router.post("/harvests", status_code=status.HTTP_201_CREATED)
def create_harvest(body: HarvestCreate, current_user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc).isoformat()
    total_rev = round(body.quantity_quintals * body.selling_price_per_quintal, 2)
    with db_session() as conn:
        cur = conn.execute(
            """
            INSERT INTO harvest_records (
                user_id, farm_id, field_id, crop_name, harvest_date, quantity_quintals,
                selling_price_per_quintal, total_revenue_inr, buyer_or_market, notes, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"],
                body.farm_id,
                body.field_id,
                body.crop_name.strip(),
                body.harvest_date,
                body.quantity_quintals,
                body.selling_price_per_quintal,
                total_rev,
                body.buyer_or_market,
                body.notes,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM harvest_records WHERE id = ?", (cur.lastrowid,)).fetchone()
    return {"harvest": dict(row)}


@router.delete("/harvests/{harvest_id}")
def delete_harvest(harvest_id: int, current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        cur = conn.execute("DELETE FROM harvest_records WHERE id = ? AND user_id = ?", (harvest_id, current_user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Harvest record not found.")
    return {"deleted": True}


@router.get("/profit/summary")
def profit_summary(current_user: dict = Depends(get_current_user)):
    uid = current_user["id"]
    with db_session() as conn:
        total_expenses = float(
            conn.execute("SELECT COALESCE(SUM(amount_inr), 0) FROM expenses WHERE user_id = ?", (uid,)).fetchone()[0]
        )
        total_revenue = float(
            conn.execute("SELECT COALESCE(SUM(total_revenue_inr), 0) FROM harvest_records WHERE user_id = ?", (uid,)).fetchone()[0]
        )
        total_acres = float(
            conn.execute("SELECT COALESCE(SUM(total_area_acres), 0) FROM farms WHERE user_id = ?", (uid,)).fetchone()[0]
        )
        breakdown_rows = conn.execute(
            "SELECT category, SUM(amount_inr) AS total FROM expenses WHERE user_id = ? GROUP BY category ORDER BY total DESC",
            (uid,),
        ).fetchall()
    net_profit = round(total_revenue - total_expenses, 2)
    profit_per_acre = round(net_profit / total_acres, 2) if total_acres > 0 else None
    return {
        "total_expenses_inr": round(total_expenses, 2),
        "gross_revenue_inr": round(total_revenue, 2),
        "net_profit_inr": net_profit,
        "total_farm_acres": round(total_acres, 2),
        "profit_per_acre_inr": profit_per_acre,
        "cost_breakdown": [{"category": r["category"], "total_inr": round(float(r["total"]), 2)} for r in breakdown_rows],
    }
