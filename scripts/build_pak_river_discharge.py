"""Build pakdata/data/pak_river_discharge.csv.gz: modelled daily river discharge at 12
fixed points on the Indus river system (GloFAS v4 via the Open-Meteo Flood API).

Source : Copernicus Emergency Management Service (CEMS), Global Flood Awareness System
         (GloFAS) v4, 0.05 deg river discharge, served by the Open-Meteo Flood API:
         https://flood-api.open-meteo.com/v1/flood   (docs: https://open-meteo.com/en/docs/flood-api)
License: GloFAS data: "CEMS-FLOODS datasets licence"
         (https://ewds.climate.copernicus.eu/licences/cems-floods): free access,
         reproduction, distribution, communication to the public, adaptation and
         combination are permitted, with the source notice "Generated using / Contains
         modified Copernicus Emergency Management Service information [year]".
         Open-Meteo's API output: CC BY 4.0 (https://open-meteo.com/en/licence).

These values are HYDROLOGICAL MODEL OUTPUT, not WAPDA/IRSA gauge measurements.

What the script does
--------------------
1. Snap check. Each site has a fixed GloFAS grid cell, found by scanning the 0.05 deg
   cells within +-0.1 deg (+-0.2 deg for Marala) of the barrage/dam and picking the
   one with the largest mean 2010 discharge, i.e. the cell on the main river channel.
   A neighbouring cell can be a tiny side catchment (0.2 m3/s instead of 6,000 m3/s),
   so the script re-checks this on every build: it asks for the 3x3 cells around the
   chosen cell and stops if the chosen one carries less than 97% of the largest mean.
2. For every site it downloads three model series from 1997-01-01 to END_DATE:
   ``seamless_v4`` (what is stored), ``consolidated_v4`` (historical runs) and
   ``forecast_v4`` (forecast-based values). Open-Meteo serves no GloFAS v4 values
   before 1997-01-01, although its docs say 1984.
3. ``source_period`` is assigned per day and verified: the seamless value must equal
   the consolidated value before the first forecast date (2023-06-01) and the forecast
   or the consolidated value from then on (Open-Meteo switches between the two day by
   day; most days equal the forecast product). Before 2022-08-01 the consolidated series
   is the GloFAS v4 reanalysis ("reanalysis"); 2022-08-01 to 2023-05-31 it is the
   consolidated continuation ("consolidated"); later days are flagged "forecast".
4. Adds calendar columns, 7- and 14-day lagged discharge of the same site, and a
   high-flow flag (discharge above the site's 95th percentile over 1997-2022 reanalysis
   days). Missing source values stay NaN; nothing is imputed.
5. Plausibility checks against known magnitudes (Tarbela mean inflow about 2,400 m3/s;
   2010 flood peaks of 20,000-35,000 m3/s on the lower Indus) and writes the CSV.

Polite use: one site and one model per request, a pause between requests, retries
with back-off (Open-Meteo answers 429 when the per-minute limit is hit), a timeout and
a descriptive User-Agent. About 50 requests in total. Long date ranges count as several
calls against Open-Meteo's free per-hour limit, so a cold build can hit it and then waits
15 minutes per retry (the 2026-12-08 build took about 1.5 hours). Raw responses are
cached in CACHE, so an interrupted build resumes without re-downloading.

Run from the repo root:  python scripts/build_pak_river_discharge.py
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

API = "https://flood-api.open-meteo.com/v1/flood"
LICENCE_PAGES = [
    ("https://ewds.climate.copernicus.eu/licences/cems-floods", "Copernicus Emergency Management Service"),
    ("https://open-meteo.com/en/licence", "CC BY 4.0"),
]
START, END_DATE = "1997-01-01", "2026-11-30"
REANALYSIS_END = pd.Timestamp("2022-07-31")  # GloFAS v4 reanalysis ends July 2022 (Open-Meteo docs)
OUT = os.path.join("pakdata", "data", "pak_river_discharge.csv.gz")
UA = {"User-Agent": "pakdata-dataset-build/0.3 (open-data Python package; one-off build script)"}
PAUSE = 8  # seconds between requests
# Raw API responses are cached outside the repo (override with PAKDATA_CACHE).
CACHE = os.environ.get("PAKDATA_CACHE", os.path.join(os.environ.get("TMP", "."), "pak_river_discharge_cache"))

# site, river, province (of the named barrage/dam), GloFAS cell centre (lat, lon) after snapping.
# The province is that of the named structure: Mangla Dam lies in Mirpur District, Azad
# Jammu and Kashmir; the cell chosen for Mangla is in the reservoir just above the dam.
SITES = [
    ("Besham Qila", "Indus", "Khyber Pakhtunkhwa", 34.825, 72.875),
    ("Tarbela", "Indus", "Khyber Pakhtunkhwa", 34.025, 72.625),
    ("Nowshera", "Kabul", "Khyber Pakhtunkhwa", 34.025, 72.025),
    ("Kalabagh", "Indus", "Punjab", 32.925, 71.425),
    ("Chashma", "Indus", "Punjab", 32.425, 71.325),
    ("Taunsa", "Indus", "Punjab", 30.575, 70.775),
    ("Guddu", "Indus", "Sindh", 28.525, 69.825),
    ("Sukkur", "Indus", "Sindh", 27.775, 68.875),
    ("Kotri", "Indus", "Sindh", 25.425, 68.275),
    ("Mangla", "Jhelum", "Azad Jammu and Kashmir", 33.225, 73.625),
    ("Marala", "Chenab", "Punjab", 32.675, 74.425),
    ("Panjnad", "Panjnad", "Punjab", 29.325, 70.975),
]
SITE_ORDER = [s[0] for s in SITES]


def fetch(url: str, tries: int = 6, timeout: int = 120) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                status, data = r.status, r.read()
            if status != 200 or not data:
                raise IOError(f"HTTP {status} with {len(data)} bytes")
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 5 * 2 ** attempt
            if isinstance(e, urllib.error.HTTPError) and e.code == 429:
                # free tier: per-minute and per-hour limits; long requests count as several calls
                reason = e.read().decode("utf-8", "replace")
                wait = 900 if "Hourly" in reason else 65
                print(f"  rate limited: {reason.strip()}")
            print(f"  retry {attempt} after {e!r}; sleeping {wait}s")
            time.sleep(wait)


def flood(lats, lons, start, end, model):
    """Query the Flood API (raw JSON cached in CACHE, so a re-run does not re-download)."""
    q = (f"{API}?latitude={','.join(f'{a:.3f}' for a in lats)}"
         f"&longitude={','.join(f'{b:.3f}' for b in lons)}&daily=river_discharge"
         f"&start_date={start}&end_date={end}&models={model}&cell_selection=nearest")
    key = os.path.join(CACHE, hashlib.sha1(q.encode()).hexdigest() + ".json")
    if os.path.exists(key):
        with open(key, "rb") as f:
            raw = f.read()
    else:
        raw = fetch(q)
        time.sleep(PAUSE)
    d = json.loads(raw)
    if isinstance(d, dict) and d.get("error"):
        raise IOError(d.get("reason"))
    if not os.path.exists(key):
        with open(key, "wb") as f:
            f.write(raw)
    return d if isinstance(d, list) else [d]


def as_series(block) -> pd.Series:
    daily = block["daily"]
    return pd.Series(pd.to_numeric(pd.Series(daily["river_discharge"]), errors="coerce").to_numpy(),
                     index=pd.to_datetime(daily["time"]), dtype=float)


def check_licences() -> None:
    for url, needle in LICENCE_PAGES:
        try:
            text = fetch(url, tries=2).decode("utf-8", "replace")
            ok = needle.lower() in text.lower()
            print(f"Licence page {url}: {'found' if ok else 'did NOT find'} {needle!r}")
        except Exception as e:  # pragma: no cover - network
            print(f"Licence page {url} not reachable ({e!r}); check it by hand.")
        time.sleep(1)


def snap_check() -> None:
    """Stop if a chosen cell is no longer the main-channel cell among its 3x3 neighbours."""
    print("Snap check (mean 2010 discharge, chosen cell vs 3x3 neighbourhood):")
    for name, river, _, la, lo in SITES:
        lats, lons = [], []
        for a in (-0.05, 0, 0.05):
            for b in (-0.05, 0, 0.05):
                lats.append(la + a)
                lons.append(lo + b)
        blocks = flood(lats, lons, "2010-01-01", "2010-12-31", "consolidated_v4")
        means = [as_series(b).mean() for b in blocks]
        chosen = means[4]
        if abs(blocks[4]["latitude"] - la) > 0.01 or abs(blocks[4]["longitude"] - lo) > 0.01:
            raise SystemExit(f"{name}: API returned cell {blocks[4]['latitude']},{blocks[4]['longitude']}")
        print(f"  {name:12s} {river:8s} chosen {chosen:8.0f} m3/s, neighbourhood max {max(means):8.0f}, "
              f"min {min(means):8.1f}")
        if chosen < 0.97 * max(means):
            raise SystemExit(f"{name}: chosen cell is not on the main channel any more")


def main() -> int:
    os.makedirs(CACHE, exist_ok=True)
    check_licences()
    snap_check()

    frames = []
    for name, river, prov, la, lo in SITES:
        print(f"Downloading {name} ({river}) at {la}, {lo}")
        s = {m: as_series(flood([la], [lo], START, END_DATE, m)[0])
             for m in ("seamless_v4", "consolidated_v4", "forecast_v4")}
        df = pd.DataFrame(s)
        first_fc = df["forecast_v4"].first_valid_index()
        before = df.index < first_fc
        # verify which product each seamless value comes from
        sc = df.loc[before].dropna(subset=["seamless_v4"])
        if not np.allclose(sc["seamless_v4"], sc["consolidated_v4"], equal_nan=False):
            raise SystemExit(f"{name}: seamless differs from consolidated before {first_fc.date()}")
        # From the first forecast date on, Open-Meteo's seamless series takes each day from
        # either the forecast or the consolidated product (they are often identical).
        sf = df.loc[~before].dropna(subset=["seamless_v4"])
        is_fc = np.isclose(sf["seamless_v4"], sf["forecast_v4"])
        is_cons = np.isclose(sf["seamless_v4"], sf["consolidated_v4"])
        if not (is_fc | is_cons).all():
            raise SystemExit(f"{name}: seamless matches neither product after {first_fc.date()}")
        print(f"  from {first_fc.date()}: {is_fc.mean():.1%} of days equal the forecast product, "
              f"{(is_cons & ~is_fc).mean():.1%} only the consolidated product")
        period = np.where(df.index <= REANALYSIS_END, "reanalysis",
                          np.where(before, "consolidated", "forecast"))
        q = df["seamless_v4"]
        out = pd.DataFrame({
            "date": df.index, "site": name, "river": river, "province": prov,
            "latitude": la, "longitude": lo,
            "year": df.index.year, "month": df.index.month, "day_of_year": df.index.day_of_year,
            "source_period": period,
            "river_discharge_lag7_m3s": q.shift(7).to_numpy(),
            "river_discharge_lag14_m3s": q.shift(14).to_numpy(),
            "river_discharge_m3s": q.to_numpy(),
        })
        p95 = q[(df.index <= REANALYSIS_END)].quantile(0.95)
        out["high_flow_p95"] = np.where(q.isna(), np.nan, (q > p95).astype(float))
        out["first_forecast_date"] = first_fc
        frames.append(out)

    df = pd.concat(frames, ignore_index=True)
    print("First forecast date per site:", sorted(set(df["first_forecast_date"].dt.date.astype(str))))
    df = df.drop(columns="first_forecast_date")
    df["high_flow_p95"] = df["high_flow_p95"].astype("Int64")
    for c in ["river_discharge_m3s", "river_discharge_lag7_m3s", "river_discharge_lag14_m3s"]:
        df[c] = df[c].round(2)
    df["site"] = pd.Categorical(df["site"], categories=SITE_ORDER)
    df = df.sort_values(["site", "date"]).reset_index(drop=True)
    df["site"] = df["site"].astype(str)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # ---- plausibility against known magnitudes --------------------------------------
    d = df.assign(date=pd.to_datetime(df["date"]))
    tarbela = d[(d.site == "Tarbela") & (d.source_period == "reanalysis")]["river_discharge_m3s"].mean()
    print(f"Tarbela mean 1997-2022: {tarbela:.0f} m3/s (gauged mean inflow is roughly 2,300-2,400 m3/s; GloFAS runs low here)")
    assert 1800 < tarbela < 3200
    peaks2010 = d[d.date.dt.year == 2010].groupby("site")["river_discharge_m3s"].max()
    print("2010 peaks (m3/s):\n" + peaks2010.reindex(SITE_ORDER).round(0).to_string())
    for s in ["Guddu", "Sukkur", "Kotri"]:
        assert 20_000 < peaks2010[s] < 40_000, s
    assert (df["river_discharge_m3s"].dropna() >= 0).all()

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, {os.path.getsize(OUT) / 1024:.1f} KB")
    print(df.groupby(["site", "source_period"], sort=False).size().unstack().reindex(SITE_ORDER).to_string())
    print("Mean discharge by site and period (m3/s):")
    print(d.groupby(["site", "source_period"])["river_discharge_m3s"].mean().unstack()
          .reindex(SITE_ORDER).round(0).to_string())
    na = df.isna().sum()
    print("Missing values per column (non-zero only):\n" + (na[na > 0].to_string() if (na > 0).any() else "  none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
