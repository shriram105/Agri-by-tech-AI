from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..database import db_session

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=150)
    password: str = Field(..., min_length=8, max_length=128)
    phone: Optional[str] = Field(None, max_length=20)
    preferred_language: str = Field("en", pattern="^(en|kn)$")
    state: Optional[str] = "Karnataka"
    district: Optional[str] = "Davangere"


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    phone: Optional[str] = Field(None, max_length=20)
    preferred_language: Optional[str] = Field(None, pattern="^(en|kn)$")
    state: Optional[str] = Field(None, max_length=80)
    district: Optional[str] = Field(None, max_length=80)
    taluk_or_village: Optional[str] = Field(None, max_length=120)
    primary_crops: Optional[str] = Field(None, max_length=250)
    experience_years: Optional[int] = Field(None, ge=0, le=80)
    preferred_unit: Optional[str] = Field(None, pattern="^(acre|hectare)$")


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest):
    email_norm = body.email.strip().lower()
    if "@" not in email_norm or "." not in email_norm.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")

    now = datetime.now(timezone.utc).isoformat()
    pw_hash = hash_password(body.password)

    with db_session() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email_norm,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="An account with this email already exists.")

        cur = conn.execute(
            """
            INSERT INTO users (full_name, email, phone, password_hash, preferred_language, role, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 'farmer', ?, ?)
            """,
            (body.full_name.strip(), email_norm, body.phone, pw_hash, body.preferred_language, now, now),
        )
        user_id = cur.lastrowid
        conn.execute(
            """
            INSERT INTO farmer_profiles (user_id, state, district, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, body.state or "Karnataka", body.district or "Davangere", now, now),
        )

    token = create_access_token(user_id=user_id, email=email_norm)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "full_name": body.full_name.strip(),
            "email": email_norm,
            "preferred_language": body.preferred_language,
        },
    }


@router.post("/login")
def login(body: LoginRequest):
    email_norm = body.email.strip().lower()
    with db_session() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email_norm,)).fetchone()
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user_id=user["id"], email=user["email"], role=user["role"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "phone": user["phone"],
            "preferred_language": user["preferred_language"],
            "role": user["role"],
        },
    }


@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    with db_session() as conn:
        profile = conn.execute(
            "SELECT * FROM farmer_profiles WHERE user_id = ?", (current_user["id"],)
        ).fetchone()
    return {
        "user": current_user,
        "profile": dict(profile) if profile else {},
    }


@router.put("/profile")
def update_profile(body: ProfileUpdateRequest, current_user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc).isoformat()
    uid = current_user["id"]
    with db_session() as conn:
        if body.full_name is not None or body.phone is not None or body.preferred_language is not None:
            conn.execute(
                """
                UPDATE users
                SET full_name = COALESCE(?, full_name),
                    phone = COALESCE(?, phone),
                    preferred_language = COALESCE(?, preferred_language),
                    updated_at = ?
                WHERE id = ?
                """,
                (body.full_name, body.phone, body.preferred_language, now, uid),
            )
        conn.execute(
            """
            UPDATE farmer_profiles
            SET state = COALESCE(?, state),
                district = COALESCE(?, district),
                taluk_or_village = COALESCE(?, taluk_or_village),
                primary_crops = COALESCE(?, primary_crops),
                experience_years = COALESCE(?, experience_years),
                preferred_unit = COALESCE(?, preferred_unit),
                updated_at = ?
            WHERE user_id = ?
            """,
            (
                body.state,
                body.district,
                body.taluk_or_village,
                body.primary_crops,
                body.experience_years,
                body.preferred_unit,
                now,
                uid,
            ),
        )
        user = conn.execute(
            "SELECT id, full_name, email, phone, preferred_language, role FROM users WHERE id = ?",
            (uid,),
        ).fetchone()
        profile = conn.execute("SELECT * FROM farmer_profiles WHERE user_id = ?", (uid,)).fetchone()
    return {"user": dict(user), "profile": dict(profile) if profile else {}}
