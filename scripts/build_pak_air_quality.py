"""Build pakdata/data/pak_air_quality.csv.gz.

Daily modelled air quality (CAMS global atmospheric composition forecasts, served by
the Open-Meteo Air Quality API) joined with same-day reanalysis weather (Open-Meteo
Historical Weather API, ERA5 family) for 10 major Pakistani cities.

Sources (all CC BY 4.0 via Open-Meteo, https://open-meteo.com/en/licence):
  * https://air-quality-api.open-meteo.com/v1/air-quality   (domains=cams_global)
  * https://archive-api.open-meteo.com/v1/archive
  * https://geocoding-api.open-meteo.com/v1/search          (GeoNames coordinates)

Run from the repo root:  python scripts/build_pak_air_quality.py
Only stdlib + numpy + pandas are used.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path("pakdata/data/pak_air_quality.csv.gz")
TZ = "Asia/Karachi"
# Earliest CAMS global data served by the Open-Meteo Air Quality API. Determined
# empirically on 2026-11-29: hourly values are null up to 2022-08-04T04:00 PKT and
# start at 2022-08-04T05:00 PKT (= 00:00 UTC). Docs say "August 2022 onwards".
# 2022-08-04 is therefore a partial day; the first complete day (2022-08-05) is kept.
AQ_START = "2022-08-04"
END = "2025-12-31"
MIN_HOURS = 20  # a daily aggregate needs >= 20 of 24 valid hourly values, else NaN

# Documented source outage. From 2022-12-13 12:00 UTC to 2022-12-15 23:00 UTC (inclusive)
# the API serves physically implausible near-zero values for every CAMS variable in every
# city (PM2.5 ~0.5-0.9 ug/m3, NO2 = 0, dust = 0, AOD ~0.04), in the middle of the Punjab
# smog season, with normal values on both sides. Checked by direct re-fetch on 2026-11-29:
# this is what the source serves, not a build bug. All CAMS hourly values in this window
# (local time below) are set to NaN; with the MIN_HOURS rule this blanks the CAMS columns
# for 2022-12-13 (17 valid hours left), 2022-12-14, 2022-12-15 and 2022-12-16 (19 left).
OUTAGE_START_PKT = pd.Timestamp("2022-12-13 17:00")
OUTAGE_END_PKT = pd.Timestamp("2022-12-16 04:00")

# Optional raw-response cache (set PAKDATA_CACHE=<dir>) so an interrupted or rate-limited
# build can resume without re-requesting what it already has.
CACHE = os.environ.get("PAKDATA_CACHE")
# Optional: PAKDATA_REUSE_WEATHER=<previous pak_air_quality.csv.gz> takes the weather
# columns from an earlier snapshot made by this script (see reused_weather()).
REUSE_WEATHER = os.environ.get("PAKDATA_REUSE_WEATHER")

CITIES = [
    "Lahore", "Karachi", "Islamabad", "Peshawar", "Faisalabad",
    "Multan", "Quetta", "Gujranwala", "Rawalpindi", "Hyderabad",
]

AQ_VARS = {  # Open-Meteo hourly name -> output column (daily mean)
    "pm2_5": "pm2_5_ugm3",
    "pm10": "pm10_ugm3",
    "nitrogen_dioxide": "no2_ugm3",
    "ozone": "o3_ugm3",
    "sulphur_dioxide": "so2_ugm3",
    "carbon_monoxide": "co_ugm3",
    "dust": "dust_ugm3",
    "aerosol_optical_depth": "aod_550nm",
}

WX_DAILY = {  # Open-Meteo daily name -> output column
    "temperature_2m_max": "temp_max_c",
    "temperature_2m_min": "temp_min_c",
    "precipitation_sum": "precip_mm",
    "wind_speed_10m_max": "wind_speed_max_kmh",
    "relative_humidity_2m_mean": "rel_humidity_mean_pct",
    "wind_direction_10m_dominant": "wind_direction_dominant_deg",
}

UA = {"User-Agent": "pakdata-dataset-builder/0.1 (open-source educational datasets)"}


def get_json(url: str, params: dict, retries: int = 4) -> dict:
    full = url + "?" + urllib.parse.urlencode(params)
    cache_file = None
    if CACHE:
        cache_file = Path(CACHE) / (hashlib.sha256(full.encode()).hexdigest()[:24] + ".json")
        if cache_file.exists():
            return json.loads(cache_file.read_text(encoding="utf-8"))
    hourly_waits = 0
    attempt = 0
    while True:
        try:
            req = urllib.request.Request(full, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode("utf-8"))
            if isinstance(data, dict) and data.get("error"):
                raise RuntimeError(data.get("reason"))
            time.sleep(3.0)  # be polite; multi-year hourly calls count as many API calls
            if cache_file:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(data), encoding="utf-8")
            return data
        except Exception as e:  # noqa: BLE001
            body = ""
            if isinstance(e, urllib.error.HTTPError):
                try:
                    body = e.read().decode("utf-8", "replace")
                except Exception:  # noqa: BLE001
                    pass
            if "Hourly API request limit" in (body + str(e)) and hourly_waits < 4:
                # shared free-tier quota: wait for the hourly window to reset
                hourly_waits += 1
                print(f"  hourly API limit hit; sleeping 16 min ({hourly_waits}/4)")
                time.sleep(16 * 60)
                continue
            attempt += 1
            if attempt >= retries:
                raise
            wait = 5 * 2 ** (attempt - 1)
            print(f"  retry {attempt} after error: {e} (sleep {wait}s)")
            time.sleep(wait)


def geocode(city: str) -> dict:
    d = get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": city, "count": 20, "language": "en", "format": "json"},
    )
    pk = [r for r in d.get("results", []) if r.get("country_code") == "PK"]
    if not pk:
        raise RuntimeError(f"No Pakistani match for {city}")
    best = max(pk, key=lambda r: r.get("population") or 0)  # the big city, not a village
    return best


def hourly_to_daily(h: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Local-time (PKT) calendar-day mean and max of hourly series."""
    df = pd.DataFrame(h)
    df["time"] = pd.to_datetime(df["time"])
    df["date"] = df["time"].dt.normalize()
    df = df.drop(columns="time")
    g = df.groupby("date")
    cnt = g.count()
    mean = g.mean()
    mean = mean.where(cnt >= MIN_HOURS)
    return mean, g.max().where(cnt >= MIN_HOURS)


def fetch_weather(lat: float, lon: float) -> pd.DataFrame:
    wx = get_json(
        "https://archive-api.open-meteo.com/v1/archive",
        {
            "latitude": lat, "longitude": lon,
            "daily": ",".join(WX_DAILY), "hourly": "boundary_layer_height",
            "start_date": AQ_START, "end_date": END, "timezone": TZ,
        },
    )
    wxd = pd.DataFrame(wx["daily"])
    wxd["date"] = pd.to_datetime(wxd["time"])
    wxd = wxd.drop(columns="time").set_index("date").rename(columns=WX_DAILY)
    blh_mean, _ = hourly_to_daily(wx["hourly"])
    wxd["boundary_layer_height_mean_m"] = blh_mean["boundary_layer_height"]
    return wxd


WX_COLS = list(WX_DAILY.values()) + ["boundary_layer_height_mean_m"]


def reused_weather(city: str) -> pd.DataFrame:
    """Weather columns from a previous snapshot built by this same script.

    The archive API weather request is unchanged between runs, so when the shared
    free-tier quota is exhausted we can re-use the weather values it returned last time
    instead of re-downloading them. Only the weather columns are reused.
    """
    old = pd.read_csv(REUSE_WEATHER, parse_dates=["date"])
    old = old[old["city"] == city].set_index("date")
    return old[WX_COLS]


def build_city(city: str) -> pd.DataFrame:
    geo = geocode(city)
    lat, lon = round(geo["latitude"], 4), round(geo["longitude"], 4)
    print(f"{city}: {lat}, {lon} ({geo.get('admin1')})")

    aq = get_json(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        {
            "latitude": lat, "longitude": lon,
            "hourly": ",".join(AQ_VARS), "domains": "cams_global",
            "start_date": AQ_START, "end_date": END, "timezone": TZ,
        },
    )
    aq_h = pd.DataFrame(aq["hourly"])
    t = pd.to_datetime(aq_h["time"])
    win = (t >= OUTAGE_START_PKT) & (t <= OUTAGE_END_PKT)
    # sanity: the window really is the artifact (no NO2/dust inside, PM2.5 < 2) ...
    assert (aq_h.loc[win, "nitrogen_dioxide"] == 0).all(), city
    assert (aq_h.loc[win, "dust"] == 0).all() and (aq_h.loc[win, "pm2_5"] < 2).all(), city
    # ... and the hours just outside it are normal (window is not too narrow). CO is
    # used because clean-air NO2 can legitimately be 0 (Quetta); CO sits at ~60 inside.
    edge = t.isin([OUTAGE_START_PKT - pd.Timedelta("1h"), OUTAGE_END_PKT + pd.Timedelta("1h")])
    assert edge.sum() == 2 and (aq_h.loc[edge, "carbon_monoxide"] > 90).all(), city
    assert (aq_h.loc[win, "carbon_monoxide"] < 70).all(), city
    aq_h.loc[win, list(AQ_VARS)] = np.nan
    print(f"  masked {int(win.sum())} outage hours")
    aq_mean, aq_max = hourly_to_daily(aq_h.to_dict("list"))
    daily = aq_mean.rename(columns=AQ_VARS)
    daily.insert(1, "pm2_5_max_ugm3", aq_max["pm2_5"])

    if REUSE_WEATHER:
        wxd = reused_weather(city)
    else:
        wxd = fetch_weather(lat, lon)

    out = daily.join(wxd, how="left").reset_index()
    out.insert(1, "city", city)
    # GeoNames calls the capital territory "Islamabad"; use the official name that
    # every other pakdata dataset uses.
    admin1 = geo.get("admin1", "")
    out.insert(2, "province", {"Islamabad": "Islamabad Capital Territory"}.get(admin1, admin1))
    out.insert(3, "latitude_deg", lat)
    out.insert(4, "longitude_deg", lon)
    # drop leading days before CAMS data starts (incl. the partial first day)
    first = out["pm2_5_ugm3"].first_valid_index()  # first CAMS day (2022-08-05)
    return out.loc[first:]


def main():
    frames = []
    for c in CITIES:
        frames.append(build_city(c))
    df = pd.concat(frames, ignore_index=True)
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day_of_year"] = df["date"].dt.dayofyear
    df["day_of_week"] = df["date"].dt.dayofweek
    cols = [
        "date", "city", "province", "latitude_deg", "longitude_deg",
        "year", "month", "day_of_year", "day_of_week",
        "pm2_5_ugm3", "pm2_5_max_ugm3", "pm10_ugm3", "no2_ugm3", "o3_ugm3",
        "so2_ugm3", "co_ugm3", "dust_ugm3", "aod_550nm",
        "temp_max_c", "temp_min_c", "precip_mm", "wind_speed_max_kmh",
        "rel_humidity_mean_pct", "boundary_layer_height_mean_m",
        "wind_direction_dominant_deg",
    ]
    df = df[cols].sort_values(["city", "date"]).reset_index(drop=True)
    rnd = {c: 2 for c in cols[9:]}
    rnd["aod_550nm"] = 4
    df = df.round(rnd)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"\nWrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB): {len(df)} rows x {df.shape[1]} cols")
    print("Date range:", df["date"].min(), "->", df["date"].max())
    print("Rows per city:", df.groupby("city").size().to_dict())
    print("Missing values per column:")
    print(df.isna().sum()[df.isna().sum() > 0].to_string() or "  none")
    print(df.groupby("city")["pm2_5_ugm3"].mean().round(1).sort_values().to_string())


if __name__ == "__main__":
    main()
