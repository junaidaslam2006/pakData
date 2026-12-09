"""Build pakdata/data/pak_disaster_displacement.csv.gz from IDMC's disaster displacement events.

Source : Internal Displacement Monitoring Centre (IDMC), Global Internal Displacement
         Database (GIDD), "Internal displacements (new displacements) associated with
         disasters", Pakistan. IDMC publishes this file itself (HDX organisation "IDMC") on
         the Humanitarian Data Exchange: https://data.humdata.org/dataset/idmc-idp-data-pak
         (file internal-displacements-new-displacements-associated-with-disasters_pak.csv).
         IDMC's own API (https://www.internal-displacement.org/database/api-documentation/)
         needs a client id, so the HDX copy published by IDMC is the open original.
License: Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO),
         as stated on the HDX dataset record (license_id "cc-by-igo"). Credit IDMC.

One row per displacement event recorded by IDMC for Pakistan, 2008 onwards. Every value
comes from IDMC's CSV. The only transformations are:
- dropping constant columns (iso3, country_name), the always-empty hazard_subtype_name,
  the numeric hazard codes whose names are kept (category, sub-category, type), and
  IDMC's rounded copies of the two figures (``*_rounded``, derived from the raw figures);
- renaming columns;
- two derived features: ``start_month`` (month of start_date) and ``duration_days``
  (end_date - start_date + 1, left missing when end_date is missing or earlier than
  start_date in the source).

Run from the repo root:  python scripts/build_pak_disaster_displacement.py
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HDX_ID = "idmc-idp-data-pak"
API = f"https://data.humdata.org/api/3/action/package_show?id={HDX_ID}"
FILE = "internal-displacements-new-displacements-associated-with-disasters_pak.csv"
OUT = os.path.join("pakdata", "data", "pak_disaster_displacement.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source Python package; build script)"}

EXPECTED = [
    "iso3", "country_name", "year", "start_date", "start_date_accuracy", "end_date",
    "end_date_accuracy", "event_name", "hazard_category", "hazard_category_name",
    "hazard_sub_category", "hazard_sub_category_name", "hazard_type", "hazard_type_name",
    "hazard_sub_type", "hazard_subtype_name", "new_displacement", "new_displacement_rounded",
    "total_displacement", "total_displacement_rounded", "event_codes",
]
RENAME = {
    "hazard_category_name": "hazard_category",
    "hazard_sub_category_name": "hazard_sub_category",
    "hazard_type_name": "hazard_type",
    "hazard_sub_type": "hazard_sub_type_code",
    "new_displacement": "new_displacements",
    "total_displacement": "idps_year_end",
}
COLUMNS = [
    "year", "start_date", "start_date_accuracy", "end_date", "end_date_accuracy",
    "start_month", "duration_days", "event_name", "event_codes",
    "hazard_category", "hazard_sub_category", "hazard_type", "hazard_sub_type_code",
    "new_displacements", "idps_year_end",
]


def fetch(url: str, tries: int = 4, timeout: int = 120) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                status, data = r.status, r.read()
            if status != 200 or not data:
                raise IOError(f"HTTP {status} with {len(data)} bytes")
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def main() -> int:
    meta = json.loads(fetch(API))["result"]
    lic = meta.get("license_id")
    if lic != "cc-by-igo":
        print(f"Unexpected licence on HDX: {lic!r}; refusing to build.")
        return 1
    org = (meta.get("organization") or {}).get("title", "")
    print(f"HDX licence: {meta.get('license_title')} | publisher: {org} | "
          f"last modified {meta.get('last_modified')}")
    res = [r for r in meta["resources"] if r.get("url", "").endswith(FILE)]
    if len(res) != 1:
        print(f"Expected one resource named {FILE}, found {len(res)}")
        return 1
    time.sleep(1)  # be polite between requests
    print(f"Downloading {res[0]['url']}")
    raw = pd.read_csv(io.BytesIO(fetch(res[0]["url"])), dtype=str, keep_default_na=False,
                      na_values=[""])

    if list(raw.columns) != EXPECTED:
        print(f"Columns changed: {list(raw.columns)}")
        return 1
    if raw["iso3"].iloc[0].startswith("#"):  # HXL hashtag row, if IDMC ever adds one
        raw = raw.iloc[1:]
    if set(raw["iso3"]) != {"PAK"}:
        print(f"Unexpected countries: {set(raw['iso3'])}")
        return 1
    if raw["hazard_subtype_name"].notna().any():
        print("hazard_subtype_name is no longer empty; keep it and update the card.")
        return 1

    # numeric codes of category/sub-category/type duplicate their names: drop before renaming
    df = raw.drop(columns=["hazard_category", "hazard_sub_category", "hazard_type"])
    df = df.rename(columns=RENAME)
    df["year"] = df["year"].astype(int)
    df["hazard_sub_type_code"] = df["hazard_sub_type_code"].astype(int)
    df["new_displacements"] = pd.to_numeric(df["new_displacements"]).astype("int64")
    df["idps_year_end"] = pd.to_numeric(df["idps_year_end"])  # NaN where IDMC gives none
    start = pd.to_datetime(df["start_date"], format="%Y-%m-%d")
    end = pd.to_datetime(df["end_date"], format="%Y-%m-%d")
    df["start_month"] = start.dt.month
    dur = (end - start).dt.days + 1
    df["duration_days"] = dur.where(dur >= 1).astype("Int64")
    n_bad_order = int((end < start).sum())

    df = df[COLUMNS].sort_values(["start_date", "event_name"]).reset_index(drop=True)
    if df.duplicated(["event_name", "start_date"]).any():
        print("Duplicate events found")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Years {df['year'].min()}-{df['year'].max()}; "
          f"{n_bad_order} rows with end_date before start_date (duration left missing)")
    print(df["hazard_type"].value_counts().to_string())
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    print("New displacements by year:")
    print(df.groupby("year")["new_displacements"].agg(["size", "sum"]).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
