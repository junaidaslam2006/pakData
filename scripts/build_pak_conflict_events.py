"""Build pakdata/data/pak_conflict_events.csv.gz from the UCDP Georeferenced Event Dataset.

Source : Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset (GED) Global
         version 26.1, CSV download https://ucdp.uu.se/downloads/ged/ged261-csv.zip,
         listed on the UCDP Dataset Download Center https://ucdp.uu.se/downloads/
License: Creative Commons Attribution 4.0 (CC BY 4.0). The download page says all UCDP
         datasets are "licensed under CC BY 4.0" and may be redistributed provided the
         relevant publications are cited (Davies, Pettersson & Oberg 2026; Sundberg &
         Melander 2013).

Why not the HDX "UCDP data for Pakistan" extract? It is a re-upload labelled CC BY-IGO;
building from UCDP's own file keeps the licence CC BY 4.0 and the provenance direct.
(The UCDP REST API now needs an access token, so the public file is used.)

The script checks that the download page still states CC BY 4.0 and still links the
GED 26.1 CSV, downloads the global zip (39 MB) into a cache directory (resuming partial
downloads: the UCDP server can be slow), keeps only events located in Pakistan
(``country_id == 770``), drops the free-text news columns (source_article,
source_headline, source_original, source_office, source_date, where_description) and
redundant/constant ids, maps UCDP's admin-1 names to the official province names,
and writes one row per event. No values are imputed, recomputed or added.

Cache: $PAKDATA_CACHE, else <system temp dir>/pakdata_cache. Delete it when done.

Run from the repo root:  python scripts/build_pak_conflict_events.py
"""

from __future__ import annotations

import html
import io
import os
import re
import sys
import tempfile
import time
import zipfile

import pandas as pd
import requests

PAGE = "https://ucdp.uu.se/downloads/"
ZIP_URL = "https://ucdp.uu.se/downloads/ged/ged261-csv.zip"
ZIP_SIZE = 39_122_522  # Content-Length of the v26.1 file (Last-Modified 2026-06-08)
OUT = os.path.join("pakdata", "data", "pak_conflict_events.csv.gz")
UA = {"User-Agent": "pakdata-build/0.3 (open-data packaging script; python-requests)"}
CACHE = os.environ.get("PAKDATA_CACHE") or os.path.join(tempfile.gettempdir(), "pakdata_cache")
PAKISTAN_ID = 770  # Gleditsch-Ward code used by UCDP

TYPE_OF_VIOLENCE = {1: "state-based", 2: "non-state", 3: "one-sided"}

# UCDP adm_1 spellings -> official pakdata province names. FATA was merged into
# Khyber Pakhtunkhwa in 2018; UCDP keeps the old name, which survives in ``adm_1_ucdp``.
PROVINCE_MAP = {
    "khyber pakhtunkhwa": "Khyber Pakhtunkhwa",
    "khyber pakhtunkwa": "Khyber Pakhtunkhwa",  # UCDP 26.1 spelling
    "north-west frontier": "Khyber Pakhtunkhwa",
    "north-west frontier province": "Khyber Pakhtunkhwa",
    "federally administered tribal areas": "Khyber Pakhtunkhwa",
    "fata": "Khyber Pakhtunkhwa",
    "balochistan": "Balochistan",
    "baluchistan": "Balochistan",
    "punjab": "Punjab",
    "sindh": "Sindh",
    "sind": "Sindh",
    "islamabad": "Islamabad Capital Territory",
    "islamabad capital territory": "Islamabad Capital Territory",
    "federal capital territory": "Islamabad Capital Territory",
    "gilgit-baltistan": "Gilgit-Baltistan",
    "gilgit baltistan": "Gilgit-Baltistan",
    "northern areas": "Gilgit-Baltistan",
    "azad kashmir": "Azad Jammu and Kashmir",
    "azad jammu and kashmir": "Azad Jammu and Kashmir",
    "azad jammu & kashmir": "Azad Jammu and Kashmir",
}

REQUIRED = [
    "id", "year", "type_of_violence", "conflict_new_id", "conflict_name", "dyad_new_id",
    "dyad_name", "side_a", "side_b", "number_of_sources", "source_article",
    "source_headline", "where_prec", "adm_1", "adm_2", "latitude", "longitude",
    "country_id", "event_clarity", "date_prec", "date_start", "date_end", "deaths_a",
    "deaths_b", "deaths_civilians", "deaths_unknown", "best", "high", "low",
]


def get(url: str, tries: int = 4, timeout: int = 60, **kw) -> requests.Response:
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=timeout, **kw)
            r.raise_for_status()
            return r
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after {e!r}; sleeping {wait}s")
            time.sleep(wait)


def download_zip(dest: str, tries: int = 30) -> None:
    """Download ZIP_URL to dest, resuming with HTTP Range after a stall or timeout."""
    for attempt in range(1, tries + 1):
        have = os.path.getsize(dest) if os.path.exists(dest) else 0
        if have == ZIP_SIZE:
            return
        if have > ZIP_SIZE:
            os.remove(dest)
            have = 0
        try:
            hdr = {**UA, "Range": f"bytes={have}-"} if have else dict(UA)
            with requests.get(ZIP_URL, headers=hdr, stream=True, timeout=(30, 120)) as r:
                if r.status_code not in (200, 206):
                    raise IOError(f"HTTP {r.status_code}")
                mode = "ab" if (have and r.status_code == 206) else "wb"
                with open(dest, mode) as f:
                    for chunk in r.iter_content(1 << 16):
                        f.write(chunk)
        except Exception as e:  # pragma: no cover - network
            print(f"  download interrupted at {have / 1e6:.1f} MB ({e!r}); retry {attempt}")
            time.sleep(min(60, 2 ** min(attempt, 6)))
    if os.path.getsize(dest) != ZIP_SIZE:
        raise IOError("Could not download the full GED zip")


def province_of(adm1) -> str | None:
    if pd.isna(adm1):
        return None
    key = re.sub(r"\s+(province|territory|state)$", "", str(adm1).strip().lower())
    return PROVINCE_MAP.get(key) or PROVINCE_MAP.get(str(adm1).strip().lower())


def main() -> int:
    # 1. licence and link check on the official download page
    page = html.unescape(re.sub(r"<[^>]+>", " ", get(PAGE).text))
    page = " ".join(page.split())
    if "licensed under CC BY 4.0" not in page or "redistribute" not in page:
        print("UCDP download page no longer states CC BY 4.0 redistribution; refusing to build.")
        return 1
    if "Georeferenced Event Dataset (GED) Global version 26.1" not in page:
        print("GED 26.1 is no longer the listed version; update ZIP_URL/ZIP_SIZE.")
        return 1
    print("Licence on UCDP download page: CC BY 4.0 (redistribution allowed with citation)")
    time.sleep(2)

    # 2. download (cached, resumable)
    os.makedirs(CACHE, exist_ok=True)
    zpath = os.path.join(CACHE, "ged261-csv.zip")
    head = requests.head(ZIP_URL, headers=UA, timeout=60, allow_redirects=True)
    size = int(head.headers.get("Content-Length", -1))
    if size != ZIP_SIZE:
        print(f"Remote file size {size} != expected {ZIP_SIZE}; UCDP changed the file.")
        return 1
    print(f"Downloading {ZIP_URL} -> {zpath}")
    download_zip(zpath)

    # 3. read, check columns, filter to Pakistan
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(names) != 1:
            print(f"Expected one CSV in the zip, found {names}")
            return 1
        # the global CSV is 270 MB, so read it in chunks and keep only Pakistan
        parts, n_global = [], 0
        with z.open(names[0]) as f:
            reader = pd.read_csv(io.TextIOWrapper(f, encoding="utf-8"), dtype=str,
                                 chunksize=50_000)
            for chunk in reader:
                missing = [c for c in REQUIRED if c not in chunk.columns]
                if missing:
                    print(f"Columns missing from GED: {missing}")
                    return 1
                n_global += len(chunk)
                parts.append(chunk[chunk["country_id"] == str(PAKISTAN_ID)])
    g = pd.concat(parts, ignore_index=True)
    for c in ["year", "type_of_violence", "where_prec", "date_prec", "event_clarity",
              "number_of_sources", "latitude", "longitude", "deaths_a", "deaths_b",
              "deaths_civilians", "deaths_unknown", "best", "high", "low", "id"]:
        g[c] = pd.to_numeric(g[c])
    print(f"Global GED: {n_global:,} events")
    print(f"Pakistan (country_id 770): {len(g):,} events")

    # 4. province mapping; events with no admin-1 (coded only to the country) are dropped
    g["province"] = g["adm_1"].map(province_of)
    unmapped = g.loc[g["adm_1"].notna() & g["province"].isna(), "adm_1"].unique()
    if len(unmapped):
        print(f"Unmapped adm_1 spellings: {list(unmapped)}")
        return 1
    no_adm1 = g["province"].isna()
    print(f"Dropped {no_adm1.sum()} events with no admin-1 location "
          f"({g.loc[no_adm1, 'best'].sum():,} best-estimate deaths)")
    print("adm_1 spellings -> province:")
    print(g.loc[~no_adm1].groupby(["adm_1", "province"]).size().to_string())
    g = g[~no_adm1]

    # 5. select, rename, tidy
    df = pd.DataFrame({
        "event_id": g["id"].astype("int64"),
        "date_start": pd.to_datetime(g["date_start"]).dt.date,
        "date_end": pd.to_datetime(g["date_end"]).dt.date,
        "year": g["year"].astype("int64"),
        "month": pd.to_datetime(g["date_start"]).dt.month.astype("int64"),
        "type_of_violence": g["type_of_violence"].map(TYPE_OF_VIOLENCE),
        "conflict_name": g["conflict_name"].str.strip(),
        "dyad_name": g["dyad_name"].str.strip(),
        "side_a": g["side_a"].str.strip(),
        "side_b": g["side_b"].str.strip(),
        "province": g["province"],
        "adm_1_ucdp": g["adm_1"].str.strip(),  # verbatim, keeps FATA as a separate unit
        "adm_2_ucdp": g["adm_2"].str.strip(),  # verbatim district/agency name; NaN if not coded
        "latitude": g["latitude"].round(4),
        "longitude": g["longitude"].round(4),
        "where_prec": g["where_prec"].astype("int64"),
        "date_prec": g["date_prec"].astype("int64"),
        "event_clarity": g["event_clarity"].astype("int64"),
        # UCDP codes -1 for "not recorded" (most events before 2013); kept as missing
        "number_of_sources": g["number_of_sources"].where(g["number_of_sources"] >= 0).astype("Int64"),
        "deaths_side_a": g["deaths_a"].astype("int64"),
        "deaths_side_b": g["deaths_b"].astype("int64"),
        "deaths_civilians": g["deaths_civilians"].astype("int64"),
        "deaths_unknown": g["deaths_unknown"].astype("int64"),
        "deaths_best": g["best"].astype("int64"),
        "deaths_low": g["low"].astype("int64"),
        "deaths_high": g["high"].astype("int64"),
    })
    if df["type_of_violence"].isna().any():
        print("Unknown type_of_violence code")
        return 1
    if df["event_id"].duplicated().any():
        print("Duplicate event ids")
        return 1
    parts = df[["deaths_side_a", "deaths_side_b", "deaths_civilians", "deaths_unknown"]].sum(axis=1)
    bad = (parts != df["deaths_best"]).sum()
    print(f"Rows where the four death components do not sum to best: {bad}")
    df = df.sort_values(["date_start", "event_id"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df):,} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Years {df['year'].min()}-{df['year'].max()}; "
          f"best-estimate deaths {df['deaths_best'].sum():,} "
          f"(low {df['deaths_low'].sum():,}, high {df['deaths_high'].sum():,})")
    print(df.groupby("type_of_violence")["deaths_best"].agg(["size", "sum"]).to_string())
    print(df.groupby("province", observed=True)["deaths_best"].agg(["size", "sum"]).to_string())
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    print(f"Cached download kept at {zpath} (delete it when done).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
