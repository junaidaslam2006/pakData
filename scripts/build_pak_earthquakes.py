"""Build pakdata/data/pak_earthquakes.csv.gz from the USGS ComCat FDSN event API.

Source: USGS ANSS Comprehensive Earthquake Catalog (ComCat),
https://earthquake.usgs.gov/fdsnws/event/1/  (US public domain).

Query: lat 23.5-37.2, lon 60.8-77.9, 1973-01-01 .. 2025-12-31 (UTC), M >= 4.0.
The catalog is requested one calendar year at a time (each year is far below the
API's 20000-row limit) with a short sleep between requests.

Run from the repo root:  python scripts/build_pak_earthquakes.py
"""

from __future__ import annotations

import io
import math
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pakdata" / "data" / "pak_earthquakes.csv.gz"
CACHE = Path(tempfile.gettempdir()) / "pakdata_cache" / "pak_earthquakes"  # raw yearly CSVs

API = "https://earthquake.usgs.gov/fdsnws/event/1/"
BOX = dict(minlatitude=23.5, maxlatitude=37.2, minlongitude=60.8, maxlongitude=77.9)
MINMAG = 4.0
YEARS = range(1973, 2026)  # 1973 .. 2025 inclusive
USER_AGENT = "pakdata-build/0.1 (open dataset build script)"

# City coordinates (decimal degrees, approximate city centres).
CITIES = {
    "Karachi": (24.8607, 67.0011),
    "Lahore": (31.5204, 74.3587),
    "Islamabad": (33.6844, 73.0479),
    "Peshawar": (34.0151, 71.5249),
    "Quetta": (30.1798, 66.9750),
    "Gilgit": (35.9208, 74.3080),
    "Muzaffarabad": (34.3700, 73.4711),
}

# USGS 'place' strings that do not end in a plain country name -> country.
# Anything not listed here and not a known country is left empty (unknown).
REGION_TO_COUNTRY = {
    "central Afghanistan": "Afghanistan",
    "northern Afghanistan": "Afghanistan",
    "eastern Afghanistan": "Afghanistan",
    "western Afghanistan": "Afghanistan",
    "southern Afghanistan": "Afghanistan",
    "southwestern Afghanistan": "Afghanistan",
    "northwestern Afghanistan": "Afghanistan",
    "northeastern Afghanistan": "Afghanistan",
    "southeastern Afghanistan": "Afghanistan",
    "Hindu Kush region": "Afghanistan",
    "eastern Iran": "Iran",
    "southeastern Iran": "Iran",
    "northeastern Iran": "Iran",
    "southern Iran": "Iran",
    "western Pakistan": "Pakistan",
    "southwestern Pakistan": "Pakistan",
    "northwestern Pakistan": "Pakistan",
    "northern Pakistan": "Pakistan",
    "southern Pakistan": "Pakistan",
    "central Pakistan": "Pakistan",
    "eastern Pakistan": "Pakistan",
    "Pakistan": "Pakistan",
    "Afghanistan": "Afghanistan",
    "India": "India",
    "Iran": "Iran",
    "Tajikistan": "Tajikistan",
    "China": "China",
    "Turkmenistan": "Turkmenistan",
    "Uzbekistan": "Uzbekistan",
    "Nepal": "Nepal",
    "Kyrgyzstan": "Kyrgyzstan",
    "southern Xinjiang, China": "China",
    "Kashmir-Xinjiang border region": "",  # disputed / multi-country: left empty
}
KNOWN_COUNTRIES = {
    "Pakistan", "Afghanistan", "India", "Iran", "Tajikistan", "China",
    "Turkmenistan", "Uzbekistan", "Nepal", "Kyrgyzstan", "Oman",
}


def fetch(params: dict, retries: int = 4) -> str:
    url = API + "query?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # network / HTTP error -> back off and retry
            if attempt == retries - 1:
                raise
            wait = 5 * 2**attempt
            print(f"  retry in {wait}s after error: {e}", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def download() -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    frames = []
    for y in YEARS:
        f = CACHE / f"{y}.csv"
        if not f.exists():
            params = dict(
                format="csv", starttime=f"{y}-01-01T00:00:00", endtime=f"{y + 1}-01-01T00:00:00",
                minmagnitude=MINMAG, orderby="time-asc", **BOX,
            )
            txt = fetch(params)
            f.write_text(txt, encoding="utf-8")
            time.sleep(1.0)
        txt = f.read_text(encoding="utf-8")
        if txt.strip():
            frames.append(pd.read_csv(io.StringIO(txt)))
    df = pd.concat(frames, ignore_index=True)
    # sanity: each yearly chunk must be complete (well under 20000)
    assert max(len(x) for x in frames) < 20000
    return df


def country_from_place(place) -> str:
    if not isinstance(place, str) or not place.strip():
        return ""
    lower = {k.lower(): v for k, v in REGION_TO_COUNTRY.items()}
    if place.strip().lower() in lower:  # e.g. "Central Afghanistan", "Southeastern Iran"
        return lower[place.strip().lower()]
    if place.startswith("off the coast of "):
        tail = place[len("off the coast of "):].strip()
        return tail if tail in KNOWN_COUNTRIES else ""
    # Kashmir region strings and multi-country "X-Y border region" strings are
    # deliberately NOT assigned a country (disputed / ambiguous) -> left empty.
    tail = place.split(", ")[-1].strip()
    if tail in KNOWN_COUNTRIES:
        return tail
    if tail in REGION_TO_COUNTRY:
        return REGION_TO_COUNTRY[tail]
    # multi-country "border region" strings and other regions -> unknown
    return ""


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def main():
    raw = download()
    n_raw = len(raw)
    types = raw["type"].value_counts().to_dict()
    df = raw[raw["type"] == "earthquake"].copy()
    df = df.drop_duplicates("id")

    t = pd.to_datetime(df["time"], utc=True)
    df["time"] = t.dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ").str[:-4] + "Z"  # ms precision
    df["year"] = t.dt.year
    df["month"] = t.dt.month

    df["country"] = df["place"].map(country_from_place)
    df["in_pakistan"] = df["country"].eq("Pakistan")

    dists = np.column_stack([
        haversine_km(df["latitude"].to_numpy(), df["longitude"].to_numpy(), la, lo)
        for la, lo in CITIES.values()
    ])
    names = np.array(list(CITIES))
    df["nearest_city"] = names[dists.argmin(axis=1)]
    df["distance_km"] = dists.min(axis=1).round(1)

    out = pd.DataFrame({
        "event_id": df["id"],
        "time": df["time"],
        "year": df["year"],
        "month": df["month"],
        "latitude": df["latitude"],
        "longitude": df["longitude"],
        "depth_km": df["depth"],
        "mag": df["mag"],
        "mag_type": df["magType"].str.lower(),
        "nst": df["nst"].astype("Int64"),
        "gap_deg": df["gap"],
        "dmin_deg": df["dmin"],
        "rms_s": df["rms"],
        "horizontal_error_km": df["horizontalError"],
        "depth_error_km": df["depthError"],
        "mag_error": df["magError"],
        "mag_nst": df["magNst"].astype("Int64"),
        "status": df["status"],
        "net": df["net"],
        "location_source": df["locationSource"],
        "mag_source": df["magSource"],
        "place": df["place"],
        "country": df["country"],
        "in_pakistan": df["in_pakistan"],
        "nearest_city": df["nearest_city"],
        "distance_km": df["distance_km"],
    })
    out = out.sort_values(["time", "event_id"]).reset_index(drop=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"raw rows: {n_raw}  event types: {types}")
    print(f"kept earthquakes: {len(out)}  -> {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
    print("country counts:", out["country"].replace("", "(unknown)").value_counts().to_dict())
    unk = out.loc[out["country"].eq(""), "place"].value_counts()
    print("unknown-country place strings:", unk.to_dict())
    big = out[out["mag"] >= 7.0][["time", "mag", "mag_type", "place"]]
    print("M>=7 events:\n" + big.to_string(index=False))


if __name__ == "__main__":
    main()
