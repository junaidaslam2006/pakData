"""Build pakdata/data/pak_macro_monthly.csv.gz from the World Bank Global Economic Monitor.

Source : World Bank, Global Economic Monitor (GEM), World Bank Indicators API source 15:
         https://api.worldbank.org/v2/country/PAK/indicator/{ID}?source=15&format=json
         Catalog: https://datacatalog.worldbank.org/search/dataset/0037798/Global-Economic-Monitor
License: Creative Commons Attribution 4.0 (CC BY 4.0), as stated on the catalog page
         (checked by this script before anything is downloaded).

One row per calendar month for Pakistan (PAK), 1990-01 .. the last month in which any
kept series has a value. The script

1. reads the GEM catalog page and refuses to build unless it states
   "Creative Commons Attribution 4.0";
2. lists every GEM indicator (``/sources/15/indicators``) and checks that each series
   used below still exists;
3. downloads each series for Pakistan, one call per indicator (the API rejects
   ``indicator/all`` with a monthly date range), with retries, a timeout and a pause;
4. checks that every kept series is genuinely monthly for Pakistan (it must not be
   a yearly value repeated over 12 months) and that dropped duplicates are still
   duplicates;
5. pivots to one row per month and writes the gzipped CSV.

Every value is taken verbatim from the API (rounded to 6 decimals). Nothing is
imputed: months a series does not cover stay empty (NaN). Two calendar columns
(``year``, ``month_of_year``) are derived from the month itself.

GEM series dropped for Pakistan (and why):
- UNEMPSA_ (unemployment rate): one annual value repeated in every month, so not monthly.
- DPANUSSPB, DPANUSSPF (exchange rate extended backward/forward): identical to DPANUSLCU
  for Pakistan in every month (Pakistan had no currency redenomination).
- DMGSRMRCHSAXD (import price index, "seas. adj."): identical to the unadjusted
  DMGSRMRCHNSXD for Pakistan in every month, so it adds nothing.
- CORESA, CPTOTSAXMZGY, DXGSRMRCHNSKD, DXGSRMRCHNSXD, DXGSRMRCHSAKD, DXGSRMRCHSAXD,
  NYGDPMKTPSA* (quarterly GDP), RETSALESSA, TOT: no Pakistan data in the API.

Run from the repo root:  python scripts/build_pak_macro_monthly.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

API = "https://api.worldbank.org/v2"
CATALOG = "https://datacatalog.worldbank.org/search/dataset/0037798/Global-Economic-Monitor"
LICENCE_TEXT = "Creative Commons Attribution 4.0"
HEADERS = {"User-Agent": "pakdata-build/0.3 (open dataset build script)"}
OUT = os.path.join("pakdata", "data", "pak_macro_monthly.csv.gz")
FIRST, LAST = "1990M01", "2026M12"
PAUSE_S = 0.5
# GEM release the shipped snapshot and its data card describe (API "lastupdated").
EXPECTED_LASTUPDATED = "2026-12-03"

# (column name, GEM code). Order here == column order in the CSV (after the date columns).
SERIES = [
    ("cpi_index", "CPTOTNSXN"),
    ("cpi_sa_index", "CPTOTSAXN"),
    ("cpi_inflation_yoy_sa_pct", "CPTOTSAXNZGY"),
    ("core_cpi_index", "CORENS"),
    ("pkr_per_usd", "DPANUSLCU"),
    ("neer_index_2010_100", "NEER"),
    ("reer_index_2010_100", "REER"),
    ("stock_market_index_pkr", "DSTKMKTXN"),
    ("stock_market_index_usd", "DSTKMKTXD"),
    ("exports_musd", "DXGSRMRCHNSCD"),
    ("exports_sa_musd", "DXGSRMRCHSACD"),
    ("imports_musd", "DMGSRMRCHNSCD"),
    ("imports_sa_musd", "DMGSRMRCHSACD"),
    ("imports_const_musd", "DMGSRMRCHNSKD"),
    ("imports_sa_const_musd", "DMGSRMRCHSAKD"),
    ("import_price_index", "DMGSRMRCHNSXD"),
    ("total_reserves_musd", "TOTRESV"),
    ("reserves_import_cover_months", "IMPCOV"),
    ("industrial_production_const_usd", "IPTOTNSKD"),
    ("industrial_production_sa_const_usd", "IPTOTSAKD"),
]
# Checked but not shipped: each must still equal the shipped column in every month.
DUPLICATES = {"DPANUSSPB": "pkr_per_usd", "DPANUSSPF": "pkr_per_usd",
              "DMGSRMRCHSAXD": "import_price_index"}


def fetch(url: str, tries: int = 5, timeout: int = 60) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            if not data:
                raise IOError("empty response")
            time.sleep(PAUSE_S)
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise RuntimeError(f"failed after {tries} tries: {url}: {e!r}")
            wait = 2 ** attempt
            if isinstance(e, urllib.error.HTTPError) and e.code == 429:
                wait = max(wait, 60)
            print(f"  retry {attempt} for {url} after {e!r}; sleeping {wait}s")
            time.sleep(wait)


def check_licence() -> None:
    html = fetch(CATALOG).decode("utf-8", "replace")
    if LICENCE_TEXT not in html:
        raise SystemExit(f"Catalog page no longer states {LICENCE_TEXT!r}; refusing to build.")
    print(f"Licence on catalog page: {LICENCE_TEXT}")


def fetch_series(code: str) -> tuple[pd.Series, str]:
    url = (f"{API}/country/PAK/indicator/{code}?source=15&format=json"
           f"&date={FIRST}:{LAST}&per_page=1000")
    d = json.loads(fetch(url))
    if not isinstance(d, list) or len(d) < 2 or d[1] is None:
        raise RuntimeError(f"no data for {code}: {str(d)[:200]}")
    if int(d[0]["pages"]) != 1:
        raise RuntimeError(f"{code}: more than one page")
    rows = d[1]
    bad = {r["country"]["id"] for r in rows} - {"PAK"}
    if bad:
        raise RuntimeError(f"{code}: unexpected countries {bad}")
    s = pd.Series({r["date"]: r["value"] for r in rows}, dtype="float64").dropna()
    if not s.index.str.fullmatch(r"\d{4}M\d{2}").all():
        raise RuntimeError(f"{code}: non-monthly dates {list(s.index[:3])}")
    s.index = pd.to_datetime(s.index.str.replace("M", "-") + "-01")
    return s.sort_index(), d[0].get("lastupdated", "")


def main() -> int:
    check_licence()

    listing = json.loads(fetch(f"{API}/sources/15/indicators?format=json&per_page=500"))
    available = {i["id"]: i["name"] for i in listing[1]}
    wanted = [c for _, c in SERIES] + list(DUPLICATES)
    missing = [c for c in wanted if c not in available]
    if missing:
        print(f"GEM no longer lists {missing}")
        return 1

    data, updated = {}, set()
    for col, code in SERIES + [(c, c) for c in DUPLICATES]:
        s, lu = fetch_series(code)
        updated.add(lu)
        data[col] = s
        print(f"  {code:15s} -> {col:38s} {len(s):4d} months "
              f"{s.index.min():%Y-%m} .. {s.index.max():%Y-%m}")
    print(f"GEM lastupdated: {sorted(updated)}")
    if updated != {EXPECTED_LASTUPDATED}:
        print(f"  NOTE: expected {EXPECTED_LASTUPDATED}; re-check the data card numbers.")

    for dup, kept in DUPLICATES.items():
        a, b = data.pop(dup).align(data[kept])
        if not np.allclose(a, b, equal_nan=True):
            print(f"{dup} now differs from {kept}; review before dropping it")
            return 1

    for col, s in data.items():
        # monthly check: a yearly value spread over 12 months would barely change m/m
        unchanged = (s.diff().dropna() == 0).mean()
        if unchanged > 0.10:
            print(f"{col}: {unchanged:.0%} of months repeat the previous value; not monthly")
            return 1

    df = pd.DataFrame(data)
    df = df.loc[df.notna().any(axis=1)].round(6)
    months = pd.date_range(df.index.min(), df.index.max(), freq="MS")
    df = df.reindex(months)  # no gaps in the calendar; absent values stay NaN
    df.index.name = "month"
    df = df.reset_index()
    df.insert(1, "year", df["month"].dt.year)
    df.insert(2, "month_of_year", df["month"].dt.month)
    df["month"] = df["month"].dt.strftime("%Y-%m-%d")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB, {df['month'].iloc[0]} .. {df['month'].iloc[-1]}")
    print("Missing values per column:")
    print(df.isna().sum().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
