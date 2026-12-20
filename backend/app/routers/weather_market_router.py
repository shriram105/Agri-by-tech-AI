
from typing import Optional
from fastapi import APIRouter, Query

from ..services.market_service import get_market_prices
from ..services.weather_service import get_weather, search_locations

router = APIRouter(prefix="/api", tags=["Weather & Market Intelligence"])


@router.get("/weather/search")
def weather_location_search(
    q: str = Query("", max_length=100)
):
    return search_locations(q)


@router.get("/weather")
def weather_forecast(
    location: str = Query("Davangere", max_length=120),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
):
    return get_weather(location=location, lat=lat, lon=lon)


@router.get("/market-prices")
def market_prices(
    state: Optional[str] = Query("Karnataka", max_length=80),
    district: Optional[str] = Query(None, max_length=80),
    market: Optional[str] = Query(None, max_length=100),
    commodity: Optional[str] = Query(None, max_length=100),
    limit: int = Query(50, ge=1, le=100),
):
    return get_market_prices(
        state=state,
        district=district,
        market=market,
        commodity=commodity,
        limit=limit
    )
