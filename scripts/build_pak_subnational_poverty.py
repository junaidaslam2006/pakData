"""Build pakdata/data/pak_subnational_poverty.csv.gz from the World Bank's SPID.

Source : World Bank, Subnational Poverty and Inequality Database (SPID), version AM26
         (September 2026), resource "Poverty and Inequality part" (XLSX, sheet "Data").
         Catalog page: https://datacatalog.worldbank.org/search/dataset/0064796
         File:         https://datacatalogfiles.worldbank.org/ddh-published/0064796/DR0092191/AM26%20-%20SPID%20data.xlsx
License: Creative Commons Attribution 4.0 (CC BY 4.0), as stated in the catalog record
         (checked through the Data Catalog API before every build).

The global file (about 18 MB, 122,757 rows for 141+ economies) is downloaded once into a
temporary directory, streamed with openpyxl, filtered to ``code == "PAK"`` and deleted.
Every number comes straight from the World Bank table. The only transformations are:

* renaming columns (units in the names);
* harmonising the four SPID region labels (the World Bank uses the survey's old
  sampling strata; two of them merge several of today's units) -- see REGIONS;
* repairing two age-group labels that the source workbook stores as Excel dates
  ("6-11" was auto-converted to 11 June, "12-17" to 17 December) -- see AGE_FROM_DATE;
* rounding to 8 decimals (shares, Gini, Theil) or 6 decimals (dollar amounts);
* dropping columns that are constant for Pakistan (code, vintage, welfare type, survey
  coverage, comparability) or that duplicate another column (rep_year == year, link,
  byvar, lvlvar, the GAUL geo_code).

The companion "Multidimensional poverty" workbook (20 Pakistan rows) is not included.

Run from the repo root:  python scripts/build_pak_subnational_poverty.py
Set PAKDATA_TMP to choose where the temporary download goes.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request

import pandas as pd
from openpyxl import load_workbook

DATASET_ID = "0064796"
API = f"https://ddh-openapi.worldbank.org/datasets/{DATASET_ID}"
CATALOG = f"https://datacatalog.worldbank.org/search/dataset/{DATASET_ID}"
RESOURCE_ID = "DR0092191"  # "Poverty and Inequality part"
OUT = os.path.join("pakdata", "data", "pak_subnational_poverty.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source educational datasets; "
                    "https://github.com/junaidaslam2006/pakData)"}

SOURCE_COLUMNS = [
    "code", "rep_year", "year", "survname", "data", "data_group", "lvlvar", "byvar",
    "vintage", "sample", "link", "geo_code", "survey_coverage", "welfaretype",
    "comparability", "ref_year", "mean2021", "poor300", "poor420", "poor830",
    "prosgap2021", "gini", "theil", "geo_code2_new",
]

# SPID "sample" label -> pakdata region name. Two SPID units merge several of today's
# official units, so this column is called "region", not "province".
#   * "North-West Frontier & Federally Administered Tribal Areas": NWFP was renamed
#     Khyber Pakhtunkhwa in 2010 and FATA was merged into it in 2018, so the unit is
#     exactly today's Khyber Pakhtunkhwa.
#   * "Punjab & Islamabad": Punjab plus Islamabad Capital Territory; no single
#     official name exists.
REGIONS = {
    "Balochistan": "Balochistan",
    "Sindh": "Sindh",
    "North-West Frontier & Federally Administered Tribal Areas": "Khyber Pakhtunkhwa",
    "Punjab & Islamabad": "Punjab and Islamabad Capital Territory",
}

# Population groups. The source workbook stores two age labels as dates (format d-mmm).
AGE_FROM_DATE = {(6, 11): "6-11", (12, 17): "12-17"}
GROUP_TYPES = {"ALL": "all", "Gender": "gender", "agegroup3": "age"}
GROUPS = {"ALL": "all", "FEMALE": "female", "MALE": "male",
          "0-5": "0-5", "6-11": "6-11", "12-17": "12-17", "17+": "17+"}

RENAME = {
    "year": "survey_year",
    "ref_year": "reference_year",
    "survname": "survey",
    "sample": "region_label",
    "geo_code2_new": "spid_geo_code",
    "mean2021": "mean_consumption_usd_ppp2021_day",
    "poor300": "poverty_headcount_300usd_share",
    "poor420": "poverty_headcount_420usd_share",
    "poor830": "poverty_headcount_830usd_share",
    "prosgap2021": "prosperity_gap_28usd",
    "gini": "gini_index",
    "theil": "theil_index",
}
ORDER = [
    "region", "region_label", "spid_geo_code", "survey", "survey_year", "reference_year",
    "group_type", "group", "mean_consumption_usd_ppp2021_day",
    "poverty_headcount_300usd_share", "poverty_headcount_420usd_share",
    "poverty_headcount_830usd_share", "prosperity_gap_28usd", "gini_index", "theil_index",
]


def fetch(url: str, dest: str | None = None, tries: int = 6, timeout: int = 180) -> bytes:
    """GET with retries. The World Bank API answers bursts with HTTP 429."""
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                status, data = r.status, r.read()
            if status != 200 or not data:
                raise IOError(f"HTTP {status} with {len(data)} bytes")
            if dest:
                with open(dest, "wb") as f:
                    f.write(data)
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 60 if "429" in str(e) else 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def group_label(value) -> str:
    if isinstance(value, (dt.datetime, dt.date)):
        key = (value.month, value.day)
        if key not in AGE_FROM_DATE:
            raise ValueError(f"Unexpected date-typed group label {value!r}")
        return AGE_FROM_DATE[key]
    if value not in GROUPS:
        raise ValueError(f"Unexpected group label {value!r}")
    return GROUPS[value]


def main() -> int:
    meta = json.loads(fetch(API))
    lic = meta["constraints"]["license"]["license_id"]
    if lic != "Creative Commons Attribution 4.0":
        print(f"Unexpected licence in the World Bank catalog: {lic!r}; refusing to build.")
        return 1
    res = [r for r in meta["resources"] if r.get("resource_unique_id") == RESOURCE_ID]
    if len(res) != 1 or not res[0].get("url", "").startswith("https://datacatalogfiles.worldbank.org/"):
        print(f"Could not find resource {RESOURCE_ID} in the catalog record")
        return 1
    url = res[0]["url"]
    print(f"Catalog: {meta['name']} -- {meta['maintenance_information'].get('version_notes')} "
          f"(modified {meta.get('modified_on')})\nLicence: {lic}\nDownloading {url}")
    time.sleep(2)

    tmp = tempfile.mkdtemp(prefix="pak_subnational_poverty_", dir=os.environ.get("PAKDATA_TMP"))
    try:
        path = os.path.join(tmp, "spid.xlsx")
        fetch(url, path)
        print(f"  {os.path.getsize(path) / 1e6:.1f} MB downloaded; filtering to Pakistan")
        wb = load_workbook(path, read_only=True)
        rows = wb["Data"].iter_rows(values_only=True)
        header = list(next(rows))
        if header != SOURCE_COLUMNS:
            print(f"Header changed: {header}")
            return 1
        pak = [r for r in rows if r[0] == "PAK"]
        wb.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    df = pd.DataFrame(pak, columns=SOURCE_COLUMNS)
    # Columns dropped below must really be constant / duplicated for Pakistan.
    checks = {
        "rep_year equals year": (df["rep_year"] == df["year"]).all(),
        "one vintage": df["vintage"].nunique() == 1,
        "consumption-based": (df["welfaretype"] == "CONS").all(),
        "national coverage": (df["survey_coverage"] == "N").all(),
        "one comparability spell": df["comparability"].nunique() == 1,
        "known regions": df["sample"].isin(list(REGIONS)).all(),
        "known group types": df["data"].isin(list(GROUP_TYPES)).all(),
    }
    for name, ok in checks.items():
        if not ok:
            print(f"Check failed: {name}")
            return 1
    print(f"  vintage {df['vintage'].iloc[0]}, comparability spell {df['comparability'].iloc[0]}")

    df["group"] = [group_label(v) for v in df["data_group"]]
    df["group_type"] = df["data"].map(GROUP_TYPES)
    df["region"] = df["sample"].map(REGIONS)
    df = df.rename(columns=RENAME)[ORDER].copy()
    df["survey_year"] = df["survey_year"].astype(int)
    for c in ["reference_year", "mean_consumption_usd_ppp2021_day", "prosperity_gap_28usd"]:
        df[c] = pd.to_numeric(df[c]).round(6)
    for c in ["poverty_headcount_300usd_share", "poverty_headcount_420usd_share",
              "poverty_headcount_830usd_share", "gini_index", "theil_index"]:
        df[c] = pd.to_numeric(df[c]).round(8)

    gorder = {g: i for i, g in enumerate(GROUPS.values())}
    df = (df.assign(_g=df["group"].map(gorder))
            .sort_values(["survey_year", "region", "_g"]).drop(columns="_g")
            .reset_index(drop=True))
    if df.duplicated(["region", "survey_year", "group"]).any():
        print("Duplicate region x year x group rows")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(df.groupby(["region"]).size().to_string())
    print(df.groupby(["group_type", "group"]).size().to_string())
    print("Survey years:", sorted(int(y) for y in df["survey_year"].unique()))
    na = df.isna().sum()
    print("Missing values:", na[na > 0].to_dict() if (na > 0).any() else "none")
    allrows = df[df["group"] == "all"]
    print("poverty_headcount_420usd_share, all people:")
    print(allrows.pivot(index="survey_year", columns="region",
                        values="poverty_headcount_420usd_share").round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
