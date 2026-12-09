"""Build pakdata/data/pak_solar_radiation.csv.gz from the World Bank / ESMAP Pakistan
solar radiation measurement stations.

Source : World Bank (ESMAP), "Pakistan - Solar Radiation Measurement Data", published on
         ENERGYDATA.info: https://energydata.info/dataset/pakistan-solar-radiation-measurement-data
         (CKAN id df745222-d876-49d8-8997-2158080b2326; also listed in the World Bank Data
         Catalog as dataset 0038550). Nine automated stations, 10-minute averages,
         quality-controlled ("_QC") CSV per station plus a header/metadata XLSX per station
         (no header file exists for Bahawalpur).
License: Creative Commons Attribution 4.0 (CC BY 4.0), as stated in the dataset's CKAN
         record (license_id "CC-BY-4.0"); the script refuses to build if that changes.

What the script does
--------------------
1. Reads the CKAN record from the ENERGYDATA.info API and checks the licence.
2. Downloads the nine "_QC" CSVs and the eight header XLSX files into memory (nothing is
   written to disk except the output file).
3. Checks the CSV columns and reads station metadata (coordinates, elevation, equipment
   tier, host institution) from the header files.
4. Cleans the 10-minute records:
   - Bahawalpur, 2015-05-11 13:20 to 2015-05-13 15:40 (303 records): the source says
     "DNI/DHI data modeled after Erbs, Klein, Duffie". Those DNI and DHI values are
     modelled, not measured, so they are set to NaN.
   - Lahore barometric pressure of 599.9-600.0 hPa (13 records, Dec 2016 - Jan 2017) is a
     sensor floor value (the station sits at 220 m, normal pressure ~985 hPa) and is set
     to NaN.
   Nothing else is changed; every other gap stays NaN.
5. Aggregates to one row per station and calendar day (timestamps as published, local time
   UTC+5). A day is kept only if the source file has all 144 ten-minute timestamps for it
   (this drops only the partial first and last day of each station). Each daily value is
   computed only if all 144 records of that variable are valid; otherwise it is NaN.
   Irradiance is integrated to daily irradiation: sum(W/m2) * (10/60) h / 1000 = kWh/m2.
6. Writes the gzipped CSV and prints a summary.

Download note: in December 2026 the ENERGYDATA.info API answered Python clients normally,
but the CDN in front of the file downloads showed a "Just a moment..." bot-check page to
Python's HTTP libraries (while plain ``curl`` and browsers got the files directly). The
script does not try to get around such a check. If it meets one, it stops and asks you to
download the CSV/XLSX files listed in the CKAN record yourself (browser or ``curl -L``)
into a folder and pass it with ``--cache-dir``; files found there are used instead of
downloading, and files the script downloads are saved there.

Run from the repo root:
    python scripts/build_pak_solar_radiation.py [--cache-dir DIR]
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import time

import numpy as np
import pandas as pd
import requests

CKAN_ID = "df745222-d876-49d8-8997-2158080b2326"
API = f"https://energydata.info/api/3/action/package_show?id={CKAN_ID}"
OUT = os.path.join("pakdata", "data", "pak_solar_radiation.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source Python dataset package; "
                    "one-off download of open data)"}
PAUSE_S = 1.5

# city in the resource name -> official province name (pakdata convention)
PROVINCE = {
    "Bahawalpur": "Punjab",
    "Hyderabad": "Sindh",
    "Islamabad": "Islamabad Capital Territory",
    "Karachi": "Sindh",
    "Khuzdar": "Balochistan",
    "Lahore": "Punjab",
    "Multan": "Punjab",
    "Peshawar": "Khyber Pakhtunkhwa",
    "Quetta": "Balochistan",
}
# Bahawalpur has no header XLSX. Coordinates are from the World Bank abstract of
# "ESMAP Tier One Meteorological Station Installation Report - Quaid-e-Azam Solar Park,
# Punjab, Pakistan" (documents.worldbank.org, doc 996751468001755382 / 161071468187798827):
# "roof of the central office at Quaid-e-Azam Solar Park (QASP) in Bahawalpur ...
# (29.325 N, 71.819 E)". Elevation is not given there, so it stays NaN. The station is
# Tier 1 (tracker + thermopiles): its CSV has no ghi_rsi column, like Islamabad's.
BAHAWALPUR_META = {
    "host_institution": "Quaid-e-Azam Solar Park (QASP)",
    "station_tier": 1, "elevation_m": np.nan, "latitude": 29.325, "longitude": 71.819,
}

IRR = ["ghi_pyr", "ghi_rsi", "dni", "dhi"]
MET = ["air_temperature", "relative_humidity", "wind_speed", "wind_speed_of_gust",
       "wind_from_direction_st_dev", "wind_from_direction", "barometric_pressure"]
EXPECTED = ["time"] + IRR + MET + ["sensor_cleaning", "comments"]
TIER1_WITHOUT_RSI = {"Bahawalpur", "Islamabad"}

COLUMNS = [
    "station", "province", "host_institution", "station_tier", "latitude", "longitude",
    "elevation_m", "date", "year", "month", "day_of_year",
    "ghi_kwh_m2_day", "ghi_rsi_kwh_m2_day", "dni_kwh_m2_day", "dhi_kwh_m2_day",
    "ghi_max_wm2",
    "air_temp_mean_c", "air_temp_min_c", "air_temp_max_c", "rel_humidity_mean_pct",
    "wind_speed_mean_ms", "wind_gust_max_ms", "pressure_mean_hpa",
    "n_records", "sensor_cleaning_records", "qc_comment",
]


class ChallengeError(RuntimeError):
    """The file host answered with a bot-check page instead of the file."""


def fetch(session: requests.Session, url: str, cache_dir: str | None = None,
          tries: int = 4, timeout: int = 180) -> bytes:
    """Return the bytes at ``url``; read/write ``cache_dir/<file name>`` when given."""
    cached = os.path.join(cache_dir, url.rsplit("/", 1)[-1]) if cache_dir else None
    if cached and os.path.exists(cached) and os.path.getsize(cached) > 0:
        with open(cached, "rb") as f:
            return f.read()
    for attempt in range(1, tries + 1):
        try:
            r = session.get(url, headers=UA, timeout=timeout, allow_redirects=True)
            if r.status_code == 403 and b"Just a moment" in r.content[:2000]:
                # The site's CDN shows an interactive bot check to some HTTP clients. We do
                # not try to get around it: download the files yourself (see --help).
                raise ChallengeError(url)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            if cached:
                os.makedirs(cache_dir, exist_ok=True)
                with open(cached, "wb") as f:
                    f.write(r.content)
            return r.content
        except ChallengeError:
            raise
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def city_of(name: str) -> str:
    # "Solar-Measurements_Pakistan_Karachi_WB-ESMAP_QC" -> "Karachi"
    return name.split("_")[2]


def read_header(raw: bytes) -> dict:
    m = pd.read_excel(io.BytesIO(raw), header=None)
    kv = {str(k).strip(): v for k, v in zip(m[0], m[1]) if pd.notna(k)}
    fields = {str(k).strip() for k in m[0].dropna()}
    missing = [c for c in EXPECTED if c not in fields and c != "ghi_rsi"]
    if missing:
        raise ValueError(f"header file lacks fields {missing}")
    if "W/m" not in str(kv.get("ghi_pyr")) or "hPa" not in str(kv.get("barometric_pressure")):
        raise ValueError("unexpected units in header file")
    if str(kv.get("Time zone")).strip() != "UTC+5":
        raise ValueError(f"unexpected time zone {kv.get('Time zone')!r}")
    tier = 1 if "Tier 1" in str(kv["Equipment"]) else 2 if "Tier 2" in str(kv["Equipment"]) else None
    return {
        "host_institution": str(kv["Host institution"]).strip(),
        "station_tier": tier,
        "elevation_m": float(kv["Elevation (m)"]),
        "latitude": float(kv["Latitude (positive north, decimal degrees)"]),
        "longitude": float(kv["Longitude (positive east, decimal degrees)"]),
    }


def full_sum(s: pd.Series) -> float:
    return s.sum() if s.notna().sum() == 144 else np.nan


def daily(df: pd.DataFrame, city: str) -> pd.DataFrame:
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"], format="%Y-%m-%d %H:%M")
    if df["time"].duplicated().any() or not df["time"].is_monotonic_increasing:
        raise ValueError(f"{city}: timestamps not unique/sorted")
    for c in IRR + MET + ["sensor_cleaning"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="raise")
    if "ghi_rsi" not in df.columns:
        df["ghi_rsi"] = np.nan

    # --- documented cleaning (see module docstring) ---
    com = df["comments"].astype("string").fillna("")
    modelled = com.str.contains("modeled", case=False)
    df.loc[modelled, ["dni", "dhi"]] = np.nan
    bad_p = df["barometric_pressure"] < 700  # physically impossible below ~1600 m
    df.loc[bad_p, "barometric_pressure"] = np.nan
    if modelled.any() or bad_p.any():
        print(f"  {city}: {modelled.sum()} modelled DNI/DHI records and "
              f"{bad_p.sum()} pressure records set to NaN")

    df["date"] = df["time"].dt.normalize()
    g = df.groupby("date")
    n = g.size()
    k = 10 / 60 / 1000  # W/m2 per 10-min record -> kWh/m2

    def stat(col, how):
        valid = g[col].count() == 144
        v = getattr(g[col], how)()
        return v.where(valid)

    out = pd.DataFrame({
        "n_records": n,
        "ghi_kwh_m2_day": g["ghi_pyr"].agg(full_sum) * k,
        "ghi_rsi_kwh_m2_day": g["ghi_rsi"].agg(full_sum) * k,
        "dni_kwh_m2_day": g["dni"].agg(full_sum) * k,
        "dhi_kwh_m2_day": g["dhi"].agg(full_sum) * k,
        "ghi_max_wm2": stat("ghi_pyr", "max"),
        "air_temp_mean_c": stat("air_temperature", "mean"),
        "air_temp_min_c": stat("air_temperature", "min"),
        "air_temp_max_c": stat("air_temperature", "max"),
        "rel_humidity_mean_pct": stat("relative_humidity", "mean"),
        "wind_speed_mean_ms": stat("wind_speed", "mean"),
        "wind_gust_max_ms": stat("wind_speed_of_gust", "max"),
        "pressure_mean_hpa": stat("barometric_pressure", "mean"),
        # records flagged as "sensor cleaned" (one Hyderabad record has the value 0.1, counted)
        "sensor_cleaning_records": (df["sensor_cleaning"] > 0).groupby(df["date"]).sum(),
        "qc_comment": g["comments"].agg(
            lambda s: "; ".join(sorted(set(s.dropna().astype(str).str.strip()))) or np.nan),
    })
    out = out[out["n_records"] == 144].reset_index()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cache-dir", default=None,
                    help="folder with (or for) the original CSV/XLSX files")
    args = ap.parse_args()
    cache = args.cache_dir
    try:
        return build(cache)
    except ChallengeError as e:
        print(f"\nThe file host showed a bot-check page for {e}.\nDownload the nine *_QC "
              f"CSVs and eight *_Header XLSX files of {API} yourself into a folder and rerun "
              f"with --cache-dir <folder>.")
        return 2


def build(cache: str | None) -> int:
    s = requests.Session()
    meta = s.get(API, headers=UA, timeout=60).json()["result"]
    if meta.get("license_id") != "CC-BY-4.0":
        print(f"Unexpected licence on ENERGYDATA.info: {meta.get('license_id')!r}; refusing to build.")
        return 1
    print(f"Licence: {meta.get('license_title')} ({meta.get('license_url')})")
    res = {r["name"]: r["url"] for r in meta["resources"]}
    qc = sorted(n for n in res if n.endswith("_QC"))
    if sorted(map(city_of, qc)) != sorted(PROVINCE):
        print(f"Unexpected station list: {qc}")
        return 1

    frames = []
    for name in qc:
        city = city_of(name)
        print(f"{city}: {res[name]}")
        time.sleep(PAUSE_S)
        raw = pd.read_csv(io.BytesIO(fetch(s, res[name], cache)), low_memory=False)
        cols = list(raw.columns)
        exp = [c for c in EXPECTED if not (city in TIER1_WITHOUT_RSI and c == "ghi_rsi")]
        if cols != exp:
            print(f"{city}: unexpected columns {cols}")
            return 1
        hname = name.replace("_QC", "_Header")
        if hname in res:
            time.sleep(PAUSE_S)
            info = read_header(fetch(s, res[hname], cache))
        elif city == "Bahawalpur":
            info = dict(BAHAWALPUR_META)
        else:
            print(f"{city}: header file missing")
            return 1
        d = daily(raw, city)
        d["station"] = city
        d["province"] = PROVINCE[city]
        for key, val in info.items():
            d[key] = val
        frames.append(d)

    df = pd.concat(frames, ignore_index=True)
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day_of_year"] = df["date"].dt.day_of_year
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    df["station_tier"] = df["station_tier"].astype(int)
    df["sensor_cleaning_records"] = df["sensor_cleaning_records"].astype(int)
    for c in ["ghi_kwh_m2_day", "ghi_rsi_kwh_m2_day", "dni_kwh_m2_day", "dhi_kwh_m2_day"]:
        df[c] = df[c].round(4)
    for c in ["air_temp_mean_c", "rel_humidity_mean_pct", "wind_speed_mean_ms", "pressure_mean_hpa"]:
        df[c] = df[c].round(2)
    df = df[COLUMNS].sort_values(["station", "date"]).reset_index(drop=True)
    if df.duplicated(["station", "date"]).any():
        print("Duplicate station-days")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"\nWrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(df.groupby("station").agg(first=("date", "min"), last=("date", "max"),
                                    days=("date", "size"),
                                    ghi_days=("ghi_kwh_m2_day", "count"),
                                    mean_ghi=("ghi_kwh_m2_day", "mean")).round(3).to_string())
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
