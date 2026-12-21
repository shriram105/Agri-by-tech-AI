
import logging
import json
from datetime import datetime, timezone, timedelta
from typing import Any, Optional

import requests

from ..config import settings
from ..database import db_session

logger = logging.getLogger(__name__)


DEFAULT_LOCATIONS = {
    "davangere": {
        "name": "Davangere, Karnataka",
        "lat": 14.4644,
        "lon": 75.9218,
    },
    "bengaluru": {
        "name": "Bengaluru, Karnataka",
        "lat": 12.9716,
        "lon": 77.5946,
    },
    "mysuru": {
        "name": "Mysuru, Karnataka",
        "lat": 12.2958,
        "lon": 76.6394,
    },
    "hubballi": {
        "name": "Hubballi, Karnataka",
        "lat": 15.3647,
        "lon": 75.1240,
    },
    "belagavi": {
        "name": "Belagavi, Karnataka",
        "lat": 15.8497,
        "lon": 74.4977,
    },
    "kalaburagi": {
        "name": "Kalaburagi, Karnataka",
        "lat": 17.3297,
        "lon": 76.8343,
    },
}


WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Freezing drizzle",
    57: "Heavy freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Heavy thunderstorm with hail",
}


def _weather_description(code: Any) -> str:
    try:
        return WEATHER_CODES.get(int(code), "Unknown conditions")
    except (TypeError, ValueError):
        return "Unknown conditions"


def _build_weather_alerts(
    current: dict[str, Any],
    daily: dict[str, Any],
) -> list[dict[str, str]]:

    alerts = []

    temp = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")

    rain_probs = daily.get("precipitation_probability_max") or []
    rain_sums = daily.get("precipitation_sum") or []

    if wind is not None and wind >= 15:
        alerts.append({
            "severity": "warning",
            "title": "High Wind Advisory",
            "message": (
                f"Wind speed is {wind} km/h. "
                "Avoid pesticide and foliar spraying during strong winds."
            ),
        })

    if temp is not None and temp >= 36:
        alerts.append({
            "severity": "warning",
            "title": "Heat Stress Advisory",
            "message": (
                f"Temperature is {temp}°C. "
                "Monitor crops for wilting and consider irrigation "
                "during cooler hours if needed."
            ),
        })

    if humidity is not None and humidity >= 85:
        alerts.append({
            "severity": "info",
            "title": "High Humidity Advisory",
            "message": (
                f"Humidity is {humidity}%. "
                "Inspect crops for fungal disease symptoms."
            ),
        })

    if rain_sums and rain_sums[0] is not None:
        if rain_sums[0] >= 20:
            alerts.append({
                "severity": "warning",
                "title": "Heavy Rain Expected",
                "message": (
                    f"Expected rainfall is {rain_sums[0]} mm. "
                    "Check field drainage and avoid unnecessary irrigation."
                ),
            })
        elif rain_sums[0] >= 5:
            alerts.append({
                "severity": "info",
                "title": "Rainfall Expected",
                "message": (
                    f"Expected rainfall is {rain_sums[0]} mm. "
                    "Consider postponing irrigation until rainfall is assessed."
                ),
            })

    if (
        rain_probs
        and rain_probs[0] is not None
        and rain_probs[0] >= 60
        and not (
            rain_sums
            and rain_sums[0] is not None
            and rain_sums[0] >= 5
        )
    ):
        alerts.append({
            "severity": "info",
            "title": "Rain Probability Alert",
            "message": (
                f"There is a {rain_probs[0]}% chance of precipitation. "
                "Plan spraying and harvesting accordingly."
            ),
        })

    return alerts


def _build_farming_advisory(
    current: dict[str, Any],
    daily: dict[str, Any],
) -> list[dict[str, str]]:

    advice = []

    temp = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")

    rain = daily.get("precipitation_sum") or []
    rain_probability = daily.get("precipitation_probability_max") or []

    if rain and rain[0] is not None and rain[0] >= 5:
        advice.append({
            "title": "Irrigation Planning",
            "message": (
                "Rain is forecast. Check soil moisture before "
                "irrigating to avoid water wastage."
            ),
        })
    elif temp is not None and temp >= 34:
        advice.append({
            "title": "Water Management",
            "message": (
                "Warm conditions are expected. Monitor soil moisture "
                "and irrigate according to crop requirements."
            ),
        })
    else:
        advice.append({
            "title": "Irrigation Planning",
            "message": (
                "Check soil moisture and crop growth stage before "
                "deciding irrigation requirements."
            ),
        })

    if wind is not None and wind >= 15:
        advice.append({
            "title": "Spraying Precaution",
            "message": (
                "Avoid spraying during strong winds. "
                "Follow the pesticide label and local agricultural guidance."
            ),
        })
    else:
        advice.append({
            "title": "Field Operations",
            "message": (
                "Check local wind conditions before spraying "
                "fertilizers or crop-protection products."
            ),
        })

    if humidity is not None and humidity >= 85:
        advice.append({
            "title": "Crop Disease Monitoring",
            "message": (
                "Inspect crops regularly for fungal symptoms "
                "during humid conditions."
            ),
        })

    if (
        rain_probability
        and rain_probability[0] is not None
        and rain_probability[0] >= 60
    ):
        advice.append({
            "title": "Rain Preparation",
            "message": (
                "Rain is likely. Check drainage channels and "
                "protect harvested produce."
            ),
        })

    return advice


def search_locations(query: str) -> dict[str, Any]:

    q = query.strip()

    if not q:
        return {
            "results": list(DEFAULT_LOCATIONS.values()),
            "source": "preset",
        }

    try:
        response = requests.get(
            settings.OPEN_METEO_GEOCODING_URL,
            params={
                "name": q,
                "count": 6,
                "language": "en",
                "format": "json",
            },
            timeout=6,
        )

        response.raise_for_status()
        data = response.json()

        results = [
            {
                "name": ", ".join(
                    filter(
                        None,
                        [
                            item.get("name"),
                            item.get("admin1"),
                            item.get("country"),
                        ],
                    )
                ),
                "lat": item["latitude"],
                "lon": item["longitude"],
            }
            for item in data.get("results", [])
        ]

        return {
            "results": results,
            "source": "open-meteo-geocoding",
        }

    except (requests.RequestException, ValueError, KeyError) as exc:

        matches = [
            value
            for key, value in DEFAULT_LOCATIONS.items()
            if q.lower() in key or q.lower() in value["name"].lower()
        ]

        return {
            "results": matches,
            "source": "offline_preset",
            "error": f"Location search unavailable: {exc}",
        }


def get_backup_weather(
    lat: float,
    lon: float,
    loc_name: str,
) -> Optional[dict[str, Any]]:
    """Get fallback weather from wttr.in."""

    try:
        response = requests.get(
            f"https://wttr.in/{lat},{lon}",
            params={"format": "j1"},
            headers={"User-Agent": "Agri-by-tech-AI/1.0"},
            timeout=12,
        )

        response.raise_for_status()

        raw = response.json()
        current_raw = raw["current_condition"][0]
        days_raw = raw.get("weather", [])

        current = {
            "temperature_2m": float(current_raw["temp_C"]),
            "relative_humidity_2m": int(current_raw["humidity"]),
            "apparent_temperature": float(current_raw["FeelsLikeC"]),
            "precipitation": float(current_raw["precipMM"]),
            "wind_speed_10m": float(current_raw["windspeedKmph"]),
            "wind_direction_10m": int(current_raw["winddirDegree"]),
            "weather_code": int(current_raw["weatherCode"]),
            "is_day": 1 if current_raw.get("isDayTime") == "yes" else 0,
        }

        daily = {
            "time": [],
            "temperature_2m_max": [],
            "temperature_2m_min": [],
            "precipitation_sum": [],
            "precipitation_probability_max": [],
            "wind_speed_10m_max": [],
            "uv_index_max": [],
            "weather_code": [],
        }

        for day in days_raw[:7]:
            hours = day.get("hourly", [])

            rain_chances = [
                int(h.get("chanceofrain", 0))
                for h in hours
            ]

            daily["time"].append(day.get("date"))
            daily["temperature_2m_max"].append(float(day["maxtempC"]))
            daily["temperature_2m_min"].append(float(day["mintempC"]))

            daily["precipitation_sum"].append(
                sum(float(h.get("precipMM", 0)) for h in hours)
            )

            daily["precipitation_probability_max"].append(
                max(rain_chances, default=0)
            )

            daily["wind_speed_10m_max"].append(
                max(
                    [float(h.get("windspeedKmph", 0)) for h in hours],
                    default=0,
                )
            )

            daily["uv_index_max"].append(
                max(
                    [float(h.get("uvIndex", 0)) for h in hours],
                    default=0,
                )
            )

            daily["weather_code"].append(
                int(hours[0].get("weatherCode", 0)) if hours else 0
            )

        payload = {
            "available": True,
            "stale": False,
            "cached": False,
            "source": "wttr.in (backup)",
            "location_name": loc_name,
            "latitude": lat,
            "longitude": lon,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "current": current,
            "daily": daily,
            "weather_description": current_raw["weatherDesc"][0]["value"],
            "alerts": _build_weather_alerts(current, daily),
            "farming_advisory": _build_farming_advisory(current, daily),
        }

        return payload

    except Exception:
        logger.exception("Backup weather provider failed")
        return None


def get_weather(
    location: str = "Davangere",
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> dict[str, Any]:

    loc_key = location.strip().lower() or "davangere"
    loc_name = location.strip() or "Davangere, Karnataka"

    if lat is None or lon is None:
        if loc_key in DEFAULT_LOCATIONS:
            selected = DEFAULT_LOCATIONS[loc_key]
            lat = selected["lat"]
            lon = selected["lon"]
            loc_name = selected["name"]
        else:
            geo = search_locations(location)

            if geo.get("results"):
                first = geo["results"][0]
                lat = first["lat"]
                lon = first["lon"]
                loc_name = first["name"]
            else:
                return {
                    "available": False,
                    "error": f"Could not resolve coordinates for '{location}'.",
                    "cached": False,
                }

    if (
        not isinstance(lat, (int, float))
        or not isinstance(lon, (int, float))
        or not -90 <= lat <= 90
        or not -180 <= lon <= 180
    ):
        return {
            "available": False,
            "error": "Invalid location coordinates.",
            "cached": False,
        }

    cache_key = f"{round(lat, 3)}:{round(lon, 3)}"
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()

    cached = None

    # STEP 1: Check database cache
    try:
        with db_session() as conn:
            cached = conn.execute(
                """
                SELECT payload_json, fetched_at
                FROM weather_records
                WHERE location_key = ?
                """,
                (cache_key,),
            ).fetchone()
    except Exception:
        logger.exception("Weather cache lookup failed")

    # STEP 2: Return fresh cache (15 minutes)
    if cached:
        try:
            cached_time = datetime.fromisoformat(
                cached["fetched_at"].replace("Z", "+00:00")
            )

            if cached_time.tzinfo is None:
                cached_time = cached_time.replace(tzinfo=timezone.utc)

            cached_data = json.loads(cached["payload_json"])

            if now - cached_time < timedelta(minutes=15):
                cached_data["cached"] = True
                cached_data["stale"] = False
                cached_data["cache_message"] = (
                    "Showing recently saved weather information."
                )
                return cached_data

        except (ValueError, TypeError, KeyError):
            logger.exception("Invalid cached weather data")

    # STEP 3: Request fresh Open-Meteo data
    try:
        response = requests.get(
            settings.OPEN_METEO_FORECAST_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "wind_speed_10m,"
                    "wind_direction_10m,"
                    "weather_code,"
                    "is_day"
                ),
                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_sum,"
                    "precipitation_probability_max,"
                    "wind_speed_10m_max,"
                    "uv_index_max,"
                    "sunrise,"
                    "sunset"
                ),
                "forecast_days": 7,
                "timezone": "Asia/Kolkata",
            },
            timeout=10,
        )

        response.raise_for_status()
        raw = response.json()

        current = raw.get("current", {})
        daily = raw.get("daily", {})

        payload = {
            "available": True,
            "stale": False,
            "cached": False,
            "source": "Open-Meteo",
            "location_name": loc_name,
            "latitude": lat,
            "longitude": lon,
            "fetched_at": now_iso,
            "current": current,
            "daily": daily,
            "weather_description": _weather_description(
                current.get("weather_code")
            ),
            "alerts": _build_weather_alerts(current, daily),
            "farming_advisory": _build_farming_advisory(current, daily),
        }

        # STEP 4: Save fresh data
        try:
            with db_session() as conn:
                conn.execute(
                    """
                    INSERT INTO weather_records
                    (
                        location_key,
                        location_name,
                        latitude,
                        longitude,
                        payload_json,
                        fetched_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?)

                    ON CONFLICT(location_key) DO UPDATE SET
                        location_name=excluded.location_name,
                        payload_json=excluded.payload_json,
                        fetched_at=excluded.fetched_at
                    """,
                    (
                        cache_key,
                        loc_name,
                        lat,
                        lon,
                        json.dumps(payload),
                        now_iso,
                    ),
                )
        except Exception:
            logger.exception("Could not save weather cache")

        return payload

    except (requests.RequestException, ValueError, KeyError):
        logger.exception("Open-Meteo request failed for %s", loc_name)

    # STEP 5: Try backup weather provider
    backup_data = get_backup_weather(lat, lon, loc_name)

    if backup_data:
        # Save backup data in cache too
        try:
            with db_session() as conn:
                conn.execute(
                    """
                    INSERT INTO weather_records
                    (
                        location_key,
                        location_name,
                        latitude,
                        longitude,
                        payload_json,
                        fetched_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?)

                    ON CONFLICT(location_key) DO UPDATE SET
                        location_name=excluded.location_name,
                        payload_json=excluded.payload_json,
                        fetched_at=excluded.fetched_at
                    """,
                    (
                        cache_key,
                        loc_name,
                        lat,
                        lon,
                        json.dumps(backup_data),
                        backup_data["fetched_at"],
                    ),
                )
        except Exception:
            logger.exception("Could not save backup weather cache")

        return backup_data

    # STEP 6: Use old cached data if both providers fail
    if cached:
        try:
            data = json.loads(cached["payload_json"])
            data["available"] = True
            data["stale"] = True
            data["cached"] = True
            data["warning"] = (
                "Live weather is temporarily unavailable. "
                "Showing previously saved weather data."
            )
            return data
        except (ValueError, TypeError, KeyError):
            logger.exception("Could not read stale weather cache")

    # STEP 7: No provider or cache available
    return {
        "available": False,
        "stale": False,
        "cached": False,
        "location_name": loc_name,
        "latitude": lat,
        "longitude": lon,
        "error": (
            "Weather service is temporarily unavailable. "
            "Please try again later."
        ),
    }
