
import json
from datetime import datetime, timezone
from typing import Any, Optional

import requests

from ..config import settings
from ..database import db_session


# Clearly labelled illustrative prices for project demonstration.
# These are NOT genuine current market prices.
DEMO_RECORDS = [
    {
        "state": "Karnataka",
        "district": "Davangere",
        "market": "Davangere",
        "commodity": "Maize",
        "variety": "Local",
        "arrival_date": "Demo Data",
        "min_price": "2000",
        "max_price": "2400",
        "modal_price": "2200",
    },
    {
        "state": "Karnataka",
        "district": "Davangere",
        "market": "Davangere",
        "commodity": "Tomato",
        "variety": "Local",
        "arrival_date": "Demo Data",
        "min_price": "1500",
        "max_price": "2500",
        "modal_price": "2000",
    },
    {
        "state": "Karnataka",
        "district": "Davangere",
        "market": "Davangere",
        "commodity": "Onion",
        "variety": "Local",
        "arrival_date": "Demo Data",
        "min_price": "1800",
        "max_price": "2600",
        "modal_price": "2200",
    },
    {
        "state": "Karnataka",
        "district": "Davangere",
        "market": "Davangere",
        "commodity": "Paddy",
        "variety": "Local",
        "arrival_date": "Demo Data",
        "min_price": "2100",
        "max_price": "2500",
        "modal_price": "2300",
    },
]


def demo_response(
    state=None,
    district=None,
    market=None,
    commodity=None,
    limit=50,
    warning=None,
):
    records = DEMO_RECORDS

    if state:
        records = [
            r for r in records
            if r["state"].lower() == state.lower()
        ]

    if district:
        records = [
            r for r in records
            if r["district"].lower() == district.lower()
        ]

    if market:
        records = [
            r for r in records
            if market.lower() in r["market"].lower()
        ]

    if commodity:
        records = [
            r for r in records
            if commodity.lower() in r["commodity"].lower()
        ]

    return {
        "available": True,
        "stale": False,
        "demo": True,
        "status": "demo",
        "source": "Illustrative Demo Data - Not Live Government Prices",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "count": len(records[:limit]),
        "records": records[:limit],
        "message": (
            "Showing illustrative demo prices. "
            "These are NOT current AGMARKNET market prices."
        ),
        "warning": warning,
    }


def get_market_prices(
    state: Optional[str] = "Karnataka",
    district: Optional[str] = None,
    market: Optional[str] = None,
    commodity: Optional[str] = None,
    limit: int = 50,
) -> dict[str, Any]:

    query_key = "|".join([
        state or "",
        district or "",
        market or "",
        commodity or "",
        str(limit),
    ]).lower()

    api_key = (settings.DATA_GOV_API_KEY or "").strip()

    # Treat placeholder values as missing API keys.
    if api_key.lower() in ("", "na", "none", "null", "your_api_key"):
        return demo_response(
            state, district, market, commodity, limit,
            "Government API key is not configured."
        )

    url = (
        "https://api.data.gov.in/resource/"
        f"{settings.DATA_GOV_AGMARKNET_RESOURCE_ID}"
    )

    params: dict[str, Any] = {
        "api-key": api_key,
        "format": "json",
        "limit": min(max(limit, 1), 100),
    }

    if state:
        params["filters[state]"] = state
    if district:
        params["filters[district]"] = district
    if market:
        params["filters[market]"] = market
    if commodity:
        params["filters[commodity]"] = commodity

    now_iso = datetime.now(timezone.utc).isoformat()

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        raw = response.json()
        records = raw.get("records", [])

        if not records:
            raise ValueError("AGMARKNET returned no records.")

        payload = {
            "available": True,
            "stale": False,
            "demo": False,
            "status": "live",
            "source": "data.gov.in AGMARKNET",
            "fetched_at": now_iso,
            "count": len(records),
            "records": records,
        }

        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO market_price_records
                (query_key, state, district, market, commodity,
                 payload_json, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(query_key) DO UPDATE SET
                    payload_json=excluded.payload_json,
                    fetched_at=excluded.fetched_at
                """,
                (
                    query_key, state, district, market, commodity,
                    json.dumps(payload), now_iso
                ),
            )

        return payload

    except Exception as exc:

        # First try previously cached genuine records.
        try:
            with db_session() as conn:
                cached = conn.execute(
                    """
                    SELECT payload_json, fetched_at
                    FROM market_price_records
                    WHERE query_key = ?
                    """,
                    (query_key,),
                ).fetchone()

            if cached:
                data = json.loads(cached["payload_json"])
                data["stale"] = True
                data["demo"] = False
                data["warning"] = (
                    "Live AGMARKNET unavailable. "
                    f"Showing cached records from {cached['fetched_at']}."
                )
                return data

        except Exception:
            pass

        # Finally show clearly labelled demonstration prices.
        return demo_response(
            state, district, market, commodity, limit,
            f"Live AGMARKNET unavailable: {str(exc)[:200]}"
        )
