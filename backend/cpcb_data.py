import os
import random
from datetime import datetime, timezone
import requests

# Starts in SIMULATED mode until you register on data.gov.in and set BREATHSAFE_CPCB_MODE=LIVE
DATA_MODE = os.getenv("BREATHSAFE_CPCB_MODE", "SIMULATED").upper()
CPCB_API_URL = os.getenv("CPCB_API_URL", "")
CPCB_API_KEY = os.getenv("CPCB_API_KEY", "")
CPCB_STATION_FILTER = os.getenv("CPCB_STATION_NAME", "")

STALE_THRESHOLD_MINUTES = 90


def _parse_timestamp(ts_str: str | None) -> datetime | None:
    """Parse either ISO-8601 timestamps or data.gov.in 'DD-MM-YYYY HH:MM:SS' format."""
    if not ts_str:
        return None
    for fmt in ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(ts_str.strip(), fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    try:
        dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def classify_freshness(source_timestamp: str | None) -> str:
    dt = _parse_timestamp(source_timestamp)
    if dt is None:
        return "UNAVAILABLE"
    age_min = abs((datetime.now(timezone.utc) - dt).total_seconds()) / 60.0
    return "FRESH" if age_min <= STALE_THRESHOLD_MINUTES else "DELAYED"


def _generate_simulated_cpcb() -> dict:
    """Explicitly labeled test data for initial software & hardware testing."""
    pm25 = round(random.uniform(45.0, 130.0), 1)
    pm10 = round(pm25 * random.uniform(1.3, 1.8), 1)
    aqi = round(min(400.0, max(60.0, pm25 * 2.0)), 0)
    return {
        "station_name": "SIMULATED STATION (Test Only - Not Live CPCB)",
        "pm25": pm25,
        "pm10": pm10,
        "aqi": aqi,
        "source_timestamp": datetime.now(timezone.utc).isoformat(),
        "freshness_status": "SIMULATED",
        "is_simulated": True,
    }


def _fetch_live_cpcb() -> dict:
    """Fetch verified hourly CPCB station records from data.gov.in when LIVE mode is enabled."""
    unavailable = {
        "station_name": CPCB_STATION_FILTER or "Unconfigured CPCB Station",
        "pm25": None,
        "pm10": None,
        "aqi": None,
        "source_timestamp": None,
        "freshness_status": "UNAVAILABLE",
        "is_simulated": False,
    }

    if not CPCB_API_URL or not CPCB_API_KEY:
        return unavailable

    params = {"api-key": CPCB_API_KEY, "format": "json", "limit": 20}
    if CPCB_STATION_FILTER:
        params["filters[station]"] = CPCB_STATION_FILTER

    try:
        resp = requests.get(CPCB_API_URL, params=params, timeout=10)
        resp.raise_for_status()
        records = resp.json().get("records", [])
    except (requests.RequestException, ValueError):
        return unavailable

    if not records:
        return unavailable

    station_name = records[0].get("station", CPCB_STATION_FILTER or "CPCB Station")
    source_ts = records[0].get("last_update")
    pm25 = None
    pm10 = None
    sub_indices: list[float] = []

    for rec in records:
        pollutant = str(rec.get("pollutant_id", "")).upper()
        raw_avg = rec.get("pollutant_avg")
        if raw_avg in (None, "NA", ""):
            continue
        try:
            val = float(raw_avg)
        except ValueError:
            continue

        sub_indices.append(val)
        if pollutant in ("PM2.5", "PM25"):
            pm25 = val
        elif pollutant == "PM10":
            pm10 = val

    # On data.gov.in CPCB real-time feed, overall station AQI is the max pollutant sub-index
    aqi = max(sub_indices) if sub_indices else None
    freshness = classify_freshness(source_ts) if (pm25 or pm10 or aqi) else "UNAVAILABLE"

    return {
        "station_name": station_name,
        "pm25": pm25,
        "pm10": pm10,
        "aqi": aqi,
        "source_timestamp": source_ts,
        "freshness_status": freshness,
        "is_simulated": False,
    }


def fetch_cpcb_data() -> dict:
    return _fetch_live_cpcb() if DATA_MODE == "LIVE" else _generate_simulated_cpcb()
