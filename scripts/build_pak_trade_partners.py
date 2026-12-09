"""Build pakdata/data/pak_trade_partners.csv.gz from the Harvard Growth Lab trade data.

Source : The Growth Lab at Harvard University, "International Trade Data (SITC, Rev. 2)",
         Harvard Dataverse, doi:10.7910/DVN/H8SFD2, file ``sitc_country_country_year.csv``
         (bilateral goods trade, every reporter x partner x year, 1962-2024).
         Partner names and regions: The Growth Lab at Harvard University,
         "Classifications Data", Harvard Dataverse, doi:10.7910/DVN/3BAL1O, files
         ``location_country.csv`` and ``location_group.csv``.
License: CC0 1.0 (public domain dedication) for both Dataverse datasets, checked through
         the Dataverse API at build time. Not required by CC0, but we cite the Growth Lab.

Dataverse file IDs change with every dataset version, so the script asks the Dataverse
API for the latest version, checks its licence, looks the files up by name, downloads
them into a scratch directory, keeps only the rows with Pakistan (PAK) as reporter and
deletes the downloads. Every trade value comes straight from the Growth Lab file. The
only additions are partner names/regions joined from the Growth Lab classification
tables and ``trade_balance_usd`` (exports minus imports).

Scratch directory: $PAKDATA_TMP, else F:/tmp/pak_trade_partners if drive F: exists,
else the system temp directory. The global file is about 46 MB.

Run from the repo root:  python scripts/build_pak_trade_partners.py
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time

import pandas as pd
import requests

TRADE_DOI = "doi:10.7910/DVN/H8SFD2"
CLASS_DOI = "doi:10.7910/DVN/3BAL1O"
DV = "https://dataverse.harvard.edu"
TRADE_FILE = "sitc_country_country_year.csv"
TOTALS_FILE = "sitc_country_year.csv"  # Pakistan's own world totals, used as a cross-check
LOC_FILE = "location_country.csv"
GROUP_FILE = "location_group.csv"
OUT = os.path.join("pakdata", "data", "pak_trade_partners.csv.gz")
HEADERS = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source Python package; polite batch download)"}
PAUSE_S = 2

TRADE_COLS = ["country_id", "country_iso3_code", "partner_country_id", "partner_iso3_code",
              "year", "export_value", "import_value"]
LOC_COLS = ["country_id", "country_iso3_code", "country_name", "country_name_short",
            "in_rankings", "former_country"]
GROUP_COLS = ["country_id", "country_iso3_code", "group_id", "group_type", "group_name",
              "group_parent_id"]
# ISO3 codes such as "NAM" (Namibia) must not be read as missing values.
READ = dict(keep_default_na=False, na_values=[""])


def scratch_dir() -> str:
    base = os.environ.get("PAKDATA_TMP") or (
        "F:/tmp/pak_trade_partners" if os.path.isdir("F:/") else tempfile.gettempdir())
    os.makedirs(base, exist_ok=True)
    return tempfile.mkdtemp(prefix="build_", dir=base)


def get(url: str, *, stream_to: str | None = None, tries: int = 4, timeout: int = 300):
    for attempt in range(1, tries + 1):
        try:
            with requests.get(url, headers=HEADERS, timeout=timeout, stream=bool(stream_to)) as r:
                r.raise_for_status()
                if stream_to is None:
                    return r.json()
                with open(stream_to, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                return stream_to
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def dataset_files(doi: str) -> tuple[dict, dict]:
    """Return (latest version metadata, {filename: file id}) after checking the licence."""
    meta = get(f"{DV}/api/datasets/:persistentId/?persistentId={doi}")["data"]["latestVersion"]
    lic = (meta.get("license") or {}).get("name")
    if lic != "CC0 1.0":
        raise SystemExit(f"Unexpected licence for {doi}: {lic!r}; refusing to build.")
    files = {}
    for f in meta["files"]:
        if f.get("restricted"):
            continue
        files[f["dataFile"]["filename"]] = f["dataFile"]["id"]
    print(f"{doi}: licence {lic}, version {meta['versionNumber']}.{meta['versionMinorNumber']}, "
          f"released {meta.get('releaseTime')}")
    return meta, files


def download(files: dict, name: str, tmp: str) -> pd.DataFrame:
    if name not in files:
        raise SystemExit(f"{name} not found in the Dataverse file list")
    path = os.path.join(tmp, name)
    print(f"Downloading {name} (file id {files[name]})")
    get(f"{DV}/api/access/datafile/{files[name]}", stream_to=path)
    time.sleep(PAUSE_S)
    return pd.read_csv(path, **READ)


def check_cols(df: pd.DataFrame, expected: list, name: str):
    if list(df.columns) != expected:
        raise SystemExit(f"Columns of {name} changed: {list(df.columns)}")


def main() -> int:
    _, trade_files = dataset_files(TRADE_DOI)
    time.sleep(PAUSE_S)
    _, class_files = dataset_files(CLASS_DOI)
    time.sleep(PAUSE_S)

    tmp = scratch_dir()
    try:
        trade = download(trade_files, TRADE_FILE, tmp)
        totals = download(trade_files, TOTALS_FILE, tmp)
        loc = download(class_files, LOC_FILE, tmp)
        groups = download(class_files, GROUP_FILE, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    check_cols(trade, TRADE_COLS, TRADE_FILE)
    check_cols(loc, LOC_COLS, LOC_FILE)
    check_cols(groups, GROUP_COLS, GROUP_FILE)
    print(f"Global file: {len(trade):,} rows, years {trade.year.min()}-{trade.year.max()}")

    pak = trade[trade["country_iso3_code"] == "PAK"].copy()
    if pak.empty or (pak["partner_iso3_code"] == "PAK").any():
        raise SystemExit("Unexpected Pakistan subset")
    if pak.duplicated(["partner_iso3_code", "year"]).any():
        raise SystemExit("Duplicate partner-year rows")
    if pak[["export_value", "import_value"]].isna().any().any() or (
            pak[["export_value", "import_value"]] < 0).any().any():
        raise SystemExit("Missing or negative trade values in the source")

    # Partner names and region groupings from the Growth Lab classification tables.
    names = loc.set_index("country_iso3_code")
    g = groups.pivot_table(index="country_iso3_code", columns="group_type",
                           values="group_name", aggfunc="first")
    unknown = set(pak["partner_iso3_code"]) - set(names.index)
    if unknown:
        raise SystemExit(f"Partners missing from {LOC_FILE}: {sorted(unknown)}")

    df = pd.DataFrame({
        "year": pak["year"].astype(int).to_numpy(),
        "partner_iso3": pak["partner_iso3_code"].to_numpy(),
    })
    df["partner_name"] = df["partner_iso3"].map(names["country_name_short"])
    df["partner_region"] = df["partner_iso3"].map(g["region"])
    df["partner_subregion"] = df["partner_iso3"].map(g["subregion"])
    df["partner_income_group"] = df["partner_iso3"].map(g["wdi_income_level"])
    df["partner_is_former_country"] = df["partner_iso3"].map(
        names["former_country"].astype(str).str.lower().eq("true"))
    df["exports_usd"] = pak["export_value"].astype("int64").to_numpy()
    df["imports_usd"] = pak["import_value"].astype("int64").to_numpy()
    df["trade_balance_usd"] = df["exports_usd"] - df["imports_usd"]
    df = df.sort_values(["year", "partner_iso3"]).reset_index(drop=True)

    # Cross-check: partner sums vs Pakistan's own world totals in sitc_country_year.csv
    tot = totals[totals["country_iso3_code"] == "PAK"].set_index("year")[
        ["export_value", "import_value"]]
    sums = df.groupby("year")[["exports_usd", "imports_usd"]].sum()
    rel = (sums.to_numpy() / tot.loc[sums.index].to_numpy() - 1)
    print(f"Partner sums vs country totals: max relative gap {abs(rel).max():.4%}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Years {df.year.min()}-{df.year.max()}, {df.partner_iso3.nunique()} partners")
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    print("Totals (USD bn), last 5 years:")
    print((sums.tail(5) / 1e9).round(2).to_string())
    last = df[df.year == df.year.max()].nlargest(5, "exports_usd")
    print("Top export partners in", df.year.max())
    print(last[["partner_name", "exports_usd", "imports_usd"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
