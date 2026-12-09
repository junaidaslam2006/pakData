"""Build pakdata/data/pak_food_prices.csv.gz from WFP's Pakistan food price series.

Source : World Food Programme (WFP), Vulnerability Analysis and Mapping (VAM) price
         database, "Pakistan - Food Prices", published by WFP itself on the
         Humanitarian Data Exchange (HDX):
         https://data.humdata.org/dataset/wfp-food-prices-for-pakistan
         (HDX lists the underlying sources as FPMA, Pakistan Bureau of Statistics, and
         Pakistan Bureau of Statistics via FAO GIEWS.)
License: Creative Commons Attribution for Intergovernmental Organisations 3.0
         (CC BY-IGO 3.0), http://creativecommons.org/licenses/by/3.0/igo/legalcode,
         as returned by the HDX CKAN API (license_id "cc-by-igo").

HDX is WFP's own publication channel for this series (the dataset belongs to the
"WFP - World Food Programme" organisation on HDX), so this is the original source,
not a re-upload.

The script asks the HDX CKAN API for the dataset record, checks the licence and
organisation, downloads the "Pakistan - Food Prices" CSV once into a temporary
directory, checks the header, cleans and writes the gzipped CSV. Every price is
taken as published. The only transformations are: mapping upper-case province
names to the official spellings, renaming columns, adding ``year`` and ``month``
from the date, dropping columns that are constant or pure identifiers
(market_id, commodity_id, admin2 = market, priceflag, pricetype, currency) and
dropping the HXL hashtag row if present. No row is added, imputed or removed.

Run from the repo root:  python scripts/build_pak_food_prices.py
"""

from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request

import pandas as pd

HDX_ID = "wfp-food-prices-for-pakistan"
API = f"https://data.humdata.org/api/3/action/package_show?id={HDX_ID}"
RESOURCE_NAME = "Pakistan - Food Prices"
OUT = os.path.join("pakdata", "data", "pak_food_prices.csv.gz")
UA = {"User-Agent": "pakdata-build/0.3 (open-source Python dataset package; "
                    "https://pypi.org/project/pakdata/)"}
PAUSE_S = 1.5

EXPECTED_HEADER = [
    "date", "admin1", "admin2", "market", "market_id", "latitude", "longitude",
    "category", "commodity", "commodity_id", "unit", "priceflag", "pricetype",
    "currency", "price", "usdprice",
]

# WFP admin1 spelling -> official pakdata province name
PROVINCE_MAP = {
    "BALOCHISTAN": "Balochistan",
    "KHYBER PAKHTUNKHWA": "Khyber Pakhtunkhwa",
    "PUNJAB": "Punjab",
    "SINDH": "Sindh",
    "ISLAMABAD": "Islamabad Capital Territory",
    "ICT": "Islamabad Capital Territory",
    "GILGIT BALTISTAN": "Gilgit-Baltistan",
    "AZAD KASHMIR": "Azad Jammu and Kashmir",
}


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
    org = (meta.get("organization") or {}).get("title", "")
    if lic != "cc-by-igo":
        print(f"Unexpected licence on HDX: {lic!r}; refusing to build.")
        return 1
    if "World Food Programme" not in org:
        print(f"Unexpected publisher on HDX: {org!r}; refusing to build.")
        return 1
    res = [r for r in meta["resources"] if r.get("name") == RESOURCE_NAME]
    if len(res) != 1:
        print(f"Expected one '{RESOURCE_NAME}' resource, found {len(res)}")
        return 1
    url = res[0]["url"]
    print(f"HDX licence: {meta.get('license_title')} ({meta.get('license_url')})")
    print(f"Publisher: {org}; last modified {res[0].get('last_modified')}")
    print(f"Downloading {url}")
    time.sleep(PAUSE_S)

    tmp = tempfile.mkdtemp(prefix="pak_food_prices_")
    try:
        path = os.path.join(tmp, "wfp_food_prices_pak.csv")
        with open(path, "wb") as f:
            f.write(fetch(url))
        raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if list(raw.columns) != EXPECTED_HEADER:
        print(f"Header changed: {list(raw.columns)}")
        return 1
    # older WFP exports carry an HXL hashtag row (#date, #adm1+name, ...) under the header
    raw = raw[~raw["date"].str.startswith("#")].copy()
    n_raw = len(raw)

    for col, allowed in [("priceflag", {"actual"}), ("pricetype", {"Retail"}),
                         ("currency", {"PKR"})]:
        vals = set(raw[col])
        if vals != allowed:
            print(f"Column {col} now has values {vals}; update the script and data card.")
            return 1
    if (raw["admin2"] != raw["market"]).any():
        print("admin2 differs from market for some rows; update the script.")
        return 1
    unknown = set(raw["admin1"]) - set(PROVINCE_MAP)
    if unknown:
        print(f"Unknown admin1 spellings: {unknown}")
        return 1

    date = pd.to_datetime(raw["date"], format="%Y-%m-%d")
    df = pd.DataFrame({
        "date": date.dt.strftime("%Y-%m-%d"),
        "year": date.dt.year,
        "month": date.dt.month,
        "province": raw["admin1"].map(PROVINCE_MAP),
        "city": raw["market"].str.strip(),
        "latitude_deg": pd.to_numeric(raw["latitude"]),
        "longitude_deg": pd.to_numeric(raw["longitude"]),
        "category": raw["category"].str.strip(),
        "commodity": raw["commodity"].str.strip(),
        "unit": raw["unit"].str.strip(),
        "price_pkr": pd.to_numeric(raw["price"], errors="coerce"),
        "price_usd": pd.to_numeric(raw["usdprice"].replace("", None), errors="coerce"),
    })
    key = ["date", "city", "commodity", "unit"]
    if df.duplicated(key).any():
        print(f"{df.duplicated(key).sum()} duplicate (date, city, commodity, unit) rows")
        return 1
    if df["price_pkr"].isna().any() or (df["price_pkr"] <= 0).any():
        print("Missing or non-positive PKR prices found")
        return 1
    df = df.sort_values(["commodity", "city", "date"]).reset_index(drop=True)
    assert len(df) == n_raw

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Dates {df['date'].min()} to {df['date'].max()}")
    print(df.groupby(["province", "city"]).size().to_string())
    print(df.groupby(["commodity", "unit"]).agg(
        rows=("price_pkr", "size"), first=("date", "min"), last=("date", "max"),
        median_pkr=("price_pkr", "median")).to_string())
    na = df.isna().sum()
    print("Missing values per column (non-zero only):")
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
