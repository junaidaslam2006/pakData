"""Build pakdata/data/pak_weather.csv.gz from the Open-Meteo Historical Weather API.

Source : Open-Meteo Historical Weather API, ERA5 reanalysis (models=era5)
         https://archive-api.open-meteo.com/v1/archive
         docs: https://open-meteo.com/en/docs/historical-weather-api
License: data CC BY 4.0 (https://open-meteo.com/en/licence); ERA5 is produced by the
         Copernicus Climate Change Service (C3S) at ECMWF.

One request per city (16 requests), with timeouts, retries + backoff and a pause
between requests. Values are stored exactly as returned by the API, except that
``sunshine_duration`` is converted from seconds to hours (rounded to 2 decimals).

Run from the repo root:  python scripts/build_pak_weather.py
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

API = "https://archive-api.open-meteo.com/v1/archive"
START, END = "2016-01-01", "2025-12-31"
TZ = "Asia/Karachi"
# Raw API responses are cached here so re-running the build does not re-request.
CACHE = Path(tempfile.gettempdir()) / "pakdata_cache" / "pak_weather"
PAUSE_S = 30  # Open-Meteo weights a 10-year, 16-variable request as many API calls
OUT = Path(__file__).resolve().parents[1] / "pakdata" / "data" / "pak_weather.csv.gz"

# City-centre coordinates (decimal degrees, WGS84) and province / territory.
CITIES = [
    ("Karachi", "Sindh", 24.8607, 67.0011),
    ("Lahore", "Punjab", 31.5497, 74.3436),
    ("Islamabad", "Islamabad Capital Territory", 33.6844, 73.0479),
    ("Rawalpindi", "Punjab", 33.5651, 73.0169),
    ("Peshawar", "Khyber Pakhtunkhwa", 34.0151, 71.5249),
    ("Quetta", "Balochistan", 30.1798, 66.9750),
    ("Faisalabad", "Punjab", 31.4504, 73.1350),
    ("Multan", "Punjab", 30.1575, 71.5249),
    ("Hyderabad", "Sindh", 25.3960, 68.3578),
    ("Sialkot", "Punjab", 32.4945, 74.5229),
    ("Gwadar", "Balochistan", 25.1264, 62.3225),
    ("Sukkur", "Sindh", 27.7052, 68.8574),
    ("Gilgit", "Gilgit-Baltistan", 35.9208, 74.3089),
    ("Skardu", "Gilgit-Baltistan", 35.2971, 75.6333),
    ("Muzaffarabad", "Azad Jammu and Kashmir", 34.3700, 73.4711),
    ("Dera Ismail Khan", "Khyber Pakhtunkhwa", 31.8313, 70.9017),
]

# API daily variable -> output column name (units in the name).
DAILY = {
    "temperature_2m_max": "temp_max_c",
    "temperature_2m_min": "temp_min_c",
    "temperature_2m_mean": "temp_mean_c",
    "apparent_temperature_max": "apparent_temp_max_c",
    "precipitation_sum": "precip_mm",
    "rain_sum": "rain_mm",
    "precipitation_hours": "precip_hours_h",
    "wind_speed_10m_max": "wind_speed_max_kmh",
    "wind_gusts_10m_max": "wind_gusts_max_kmh",
    "wind_direction_10m_dominant": "wind_dir_dominant_deg",
    "shortwave_radiation_sum": "shortwave_radiation_mj_m2",
    "relative_humidity_2m_mean": "rel_humidity_mean_pct",
    "cloud_cover_mean": "cloud_cover_mean_pct",
    "surface_pressure_mean": "surface_pressure_mean_hpa",
    "et0_fao_evapotranspiration": "et0_mm",
    "sunshine_duration": "sunshine_duration_s",  # converted to hours below
}

COLUMNS = [
    "date", "city", "province", "latitude", "longitude", "grid_latitude", "grid_longitude",
    "elevation_m", "year", "month", "day_of_year",
    "temp_max_c", "temp_min_c", "temp_mean_c", "apparent_temp_max_c",
    "precip_mm", "rain_mm", "precip_hours_h",
    "wind_speed_max_kmh", "wind_gusts_max_kmh", "wind_dir_dominant_deg",
    "shortwave_radiation_mj_m2", "sunshine_duration_h", "cloud_cover_mean_pct",
    "rel_humidity_mean_pct", "surface_pressure_mean_hpa", "et0_mm",
]


def fetch(lat: float, lon: float, retries: int = 5) -> tuple[dict, bool]:
    """Return (json, from_cache)."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": START,
        "end_date": END,
        "timezone": TZ,
        "models": "era5",
        "daily": ",".join(DAILY),
    }
    url = API + "?" + urllib.parse.urlencode(params)
    cache_file = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".json")
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8")), True
    req = urllib.request.Request(url, headers={"User-Agent": "pakdata-build/0.1"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read().decode("utf-8")
            js = json.loads(raw)
            if "daily" not in js:
                raise ValueError(f"unexpected response: {raw[:200]}")
            CACHE.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(raw, encoding="utf-8")
            return js, False
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            if attempt == retries - 1:
                raise
            rate_limited = isinstance(e, urllib.error.HTTPError) and e.code == 429
            reason = ""
            if rate_limited:
                try:
                    reason = json.loads(e.read().decode("utf-8")).get("reason", "")
                except Exception:
                    pass
            if "Hourly" in reason or "Daily" in reason:
                # The free tier counts a 10-year, 16-variable request as ~420 calls, so the
                # 5,000/hour budget covers ~11 cities. Stop; re-run later (cache resumes).
                raise SystemExit(f"Open-Meteo: {reason} Re-run later; finished cities are "
                                 f"cached in {CACHE}.")
            wait = (65 if rate_limited else 5) * 2**attempt
            print(f"  request failed ({e} {reason}); retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError("unreachable")


def main() -> None:
    frames = []
    for i, (city, prov, lat, lon) in enumerate(CITIES):
        print(f"[{i + 1}/{len(CITIES)}] {city}")
        js, cached = fetch(lat, lon)
        if not cached and i < len(CITIES) - 1:
            time.sleep(PAUSE_S)
        d = pd.DataFrame(js["daily"])
        d = d.rename(columns={"time": "date", **DAILY})
        d["city"], d["province"] = city, prov
        d["latitude"], d["longitude"] = lat, lon
        d["grid_latitude"], d["grid_longitude"] = js["latitude"], js["longitude"]
        d["elevation_m"] = js["elevation"]
        frames.append(d)

    df = pd.concat(frames, ignore_index=True)
    dt = pd.to_datetime(df["date"])
    df["year"], df["month"], df["day_of_year"] = dt.dt.year, dt.dt.month, dt.dt.dayofyear
    df["sunshine_duration_h"] = (df.pop("sunshine_duration_s") / 3600).round(2)
    df["grid_latitude"] = df["grid_latitude"].round(4)
    df["grid_longitude"] = df["grid_longitude"].round(4)
    df = df[COLUMNS].sort_values(["city", "date"]).reset_index(drop=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0}, float_format="%.10g")

    print(f"\nwrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
    print(f"rows={len(df)} cols={df.shape[1]} cities={df['city'].nunique()} "
          f"dates={df['date'].min()}..{df['date'].max()}")
    na = df.isna().sum()
    print("missing values per column:", dict(na[na > 0]) or "none")
    print(df.groupby("city")[["grid_latitude", "grid_longitude", "elevation_m"]].first())


if __name__ == "__main__":
    main()
