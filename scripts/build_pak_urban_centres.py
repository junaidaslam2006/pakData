"""Build pakdata/data/pak_urban_centres.csv.gz from the GHSL Urban Centre Database (GHS-UCDB).

Source : European Commission, Joint Research Centre (JRC), GHS-UCDB R2024A V1-2,
         "Stats in the City - the GHSL Urban Centre Database 2025". Regional package for
         Central and Southern Asia (one GeoPackage, one layer per thematic domain):
         https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/GHS_UCDB_REGION_R2024A/GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A/V1-2/
         Dataset page: https://human-settlement.emergency.copernicus.eu/ghs_ucdb_2024.php
         DOI: https://doi.org/10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd
License: Creative Commons Attribution 4.0 (CC BY 4.0), per
         https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/copyright.txt
         (this script checks that notice before downloading the data).

The UCDB has ~2,600 attributes per urban centre. This script keeps 34 columns for the
299 urban centres whose country (GADM 4.1, ``GC_CNT_GAD_2025``) is Pakistan. Kept
attributes were computed by the JRC from JRC data (GHSL population, built-up and
settlement grids; EDGAR v8.1 air-pollutant emissions; CEMS/GloFAS flood hazard maps) or
from inputs whose licences allow redistribution with attribution (Copernicus C3S
bioclimatic indicators, Copernicus GLO-90 DEM, Kummu et al. gridded GDP, Beck et al.
Koppen-Geiger map, World Bank major river basins, Landsat NDVI). Attributes built from
inputs with restrictive or unclear third-party terms are NOT kept, for example:
subnational HDI (Global Data Lab), internet speed (Ookla, CC BY-NC-SA), conflict events
(ACLED, UCDP), protected areas (WDPA, non-commercial), health facilities (healthsites.io,
ODbL), roads (Overture/OSM, ODbL), the capital-city flag (Wikipedia/Google Maps), the list
of alternative place names (OSM), and the CO2/GHG totals (which include IEA-EDGAR CO2).

Transformations: rows filtered to Pakistan; units converted (m2 -> km2, PPP dollars ->
million PPP dollars); the centroid (stored by the UCDB in World Mollweide metres,
ESRI:54009) converted to WGS84 latitude/longitude; Koppen-Geiger class numbers mapped to
their letter codes (Beck et al. 2018 legend); columns renamed; values rounded. One column
is derived: ``pop_growth_2000_2020_pct = 100 * (pop_2020 / pop_2000 - 1)``, checked
against the UCDB's own population growth rate ``SD_LUE_PGR_2000_2020``. Nothing is
imputed; missing values stay NaN.

The 67 MB zip is served slowly, so only its GeoPackage member (26 MB compressed) is
fetched, with resumable HTTP Range requests. Partial downloads are kept in
``<tempdir>/pak_urban_centres`` (override with --cache DIR) so an interrupted run resumes;
they are deleted after a successful build unless --keep-cache is given.

Run from the repo root:  python scripts/build_pak_urban_centres.py [--cache DIR]
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import urllib.request
import zipfile

import numpy as np
import pandas as pd

BASE = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/"
COPYRIGHT_URL = BASE + "copyright.txt"
ZIP_NAME = "GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A_V1_2.zip"
ZIP_URL = (BASE + "GHS_UCDB_REGION_R2024A/GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A/"
           "V1-2/" + ZIP_NAME)
GPKG_NAME = "GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A.gpkg"
OUT = os.path.join("pakdata", "data", "pak_urban_centres.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-data packaging script; python-urllib)"}
COUNTRY = "Pakistan"
N_EXPECTED = 299  # Pakistan urban centres in GHS-UCDB R2024A V1-2

# (source attribute, output column, multiplier, decimals). None = keep as is.
# GHS-POP epochs 2025 and 2030 are model projections, so their columns end in _proj.
COLUMNS = [
    ("GC_UCN_MAI_2025", "name", None, None),
    ("GC_UCA_KM2_2025", "area_km2", 1, 2),
    ("GC_UCB_YOB_2025", "year_of_birth", 1, 0),
    ("GC_PLS_SCR_2025", "plausibility", None, None),
    ("GH_POP_TOT_1975", "pop_1975", 1, 0),
    ("GH_POP_TOT_1990", "pop_1990", 1, 0),
    ("GH_POP_TOT_2000", "pop_2000", 1, 0),
    ("GH_POP_TOT_2010", "pop_2010", 1, 0),
    ("GH_POP_TOT_2015", "pop_2015", 1, 0),
    ("GH_POP_TOT_2020", "pop_2020", 1, 0),
    ("GH_POP_TOT_2025", "pop_2025_proj", 1, 0),
    ("GH_POP_TOT_2030", "pop_2030_proj", 1, 0),
    ("GH_BUS_TOT_1975", "built_up_1975_km2", 1e-6, 4),
    ("GH_BUS_TOT_2000", "built_up_2000_km2", 1e-6, 4),
    ("GH_BUS_TOT_2020", "built_up_2020_km2", 1e-6, 4),
    ("GH_BUS_NRE_2020", "built_up_nonres_2020_km2", 1e-6, 4),
    ("GH_BUH_AVG_2020", "building_height_avg_2020_m", 1, 3),
    ("SC_GDP_SUM_2000", "gdp_ppp_2000_musd", 1e-6, 2),
    ("SC_GDP_SUM_2020", "gdp_ppp_2020_musd", 1e-6, 2),
    ("EM_PM2_TOT_2000", "pm25_emissions_2000_t", 1, 2),
    ("EM_PM2_TOT_2020", "pm25_emissions_2020_t", 1, 2),
    ("EM_NOX_TOT_2020", "nox_emissions_2020_t", 1, 2),
    ("CL_B01_CUR_2010", "temp_mean_2010s_c", 1, 3),
    ("CL_B12_CUR_2010", "precip_annual_2010s_mm", 1, 2),
    ("CL_KOP_CUR_2025", "koppen_class", None, None),
    ("GE_ELV_AVG_2025", "elevation_avg_m", 1, 2),
    ("GE_MRB_MAI_2025", "river_basin", None, None),
    ("GR_AVG_GRN_2000", "greenness_2000_ndvi", 1, 4),
    ("GR_AVG_GRN_2020", "greenness_2020_ndvi", 1, 4),
    ("EX_100_SHP_2020", "flood_exposed_pop_share_100yr_2020_pct", 1, 2),
]
CHECK_ONLY = ["SD_LUE_PGR_2000_2020"]  # read to validate the derived growth column

# Koppen-Geiger legend of Beck et al. (2018), Sci Data 5:180214 (class number -> code)
KOPPEN = {
    1: "Af", 2: "Am", 3: "Aw", 4: "BWh", 5: "BWk", 6: "BSh", 7: "BSk", 8: "Csa", 9: "Csb",
    10: "Csc", 11: "Cwa", 12: "Cwb", 13: "Cwc", 14: "Cfa", 15: "Cfb", 16: "Cfc", 17: "Dsa",
    18: "Dsb", 19: "Dsc", 20: "Dsd", 21: "Dwa", 22: "Dwb", 23: "Dwc", 24: "Dwd", 25: "Dfa",
    26: "Dfb", 27: "Dfc", 28: "Dfd", 29: "ET", 30: "EF",
}

ORDER = [
    "ucdb_id", "name", "latitude", "longitude", "area_km2", "year_of_birth", "plausibility",
    "pop_1975", "pop_1990", "pop_2000", "pop_2010", "pop_2015", "pop_2020",
    "pop_2025_proj", "pop_2030_proj", "pop_growth_2000_2020_pct",
    "built_up_1975_km2", "built_up_2000_km2", "built_up_2020_km2", "built_up_nonres_2020_km2",
    "building_height_avg_2020_m", "gdp_ppp_2000_musd", "gdp_ppp_2020_musd",
    "pm25_emissions_2000_t", "pm25_emissions_2020_t", "nox_emissions_2020_t",
    "temp_mean_2010s_c", "precip_annual_2010s_mm", "koppen_class", "elevation_avg_m",
    "river_basin", "greenness_2000_ndvi", "greenness_2020_ndvi",
    "flood_exposed_pop_share_100yr_2020_pct",
]


def fetch(url: str, tries: int = 5, timeout: int = 120) -> bytes:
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
            wait = 10 * 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def get_range(url: str, start: int, end: int, dest: str, tries: int = 40, timeout: int = 180) -> None:
    """Fetch bytes ``start..end`` (inclusive) of ``url`` into ``dest``, resuming a partial file."""
    want = end - start + 1
    err = None
    for attempt in range(1, tries + 1):
        have = os.path.getsize(dest) if os.path.exists(dest) else 0
        if have >= want:
            return
        headers = dict(UA, Range=f"bytes={start + have}-{end}")
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status != 206:
                    raise IOError(f"server ignored the Range header (HTTP {r.status})")
                with open(dest, "ab") as f:
                    while True:
                        chunk = r.read(1 << 16)
                        if not chunk:
                            break
                        f.write(chunk)
            if os.path.getsize(dest) >= want:
                return
            err = IOError("connection closed early")
        except Exception as e:  # pragma: no cover - network
            err = e
        if attempt == tries:
            raise IOError(f"download failed after {tries} attempts: {err!r}")
        wait = min(300, 15 * attempt)
        print(f"  attempt {attempt}: {err!r}; have {os.path.getsize(dest) if os.path.exists(dest) else 0:,}"
              f" of {want:,} bytes; sleeping {wait}s")
        time.sleep(wait)


def fetch_zip_member(url: str, member: str, cache: str) -> str:
    """Download only one member of a remote zip, using HTTP Range requests.

    The 67 MB regional zip also holds an XLSX copy of the same table; only the GeoPackage
    (26 MB compressed) is needed. The zip's central directory (at its end) gives the
    member's offset; the member's bytes are then fetched (resumably, cached in ``cache``)
    and placed at the same offsets in a local sparse copy of the zip, which ``zipfile``
    reads and CRC-checks as usual. Returns the path of that local zip.
    """
    req = urllib.request.Request(url, headers=dict(UA, Range="bytes=-65536"))
    for attempt in range(1, 9):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                tail, total = r.read(), int(r.headers["Content-Range"].rsplit("/", 1)[1])
            break
        except Exception as e:  # pragma: no cover - network
            if attempt == 8:
                raise
            print(f"  zip directory: {e!r}; retrying in {20 * attempt}s")
            time.sleep(20 * attempt)
    print(f"  remote zip size {total:,} bytes")
    local = os.path.join(cache, os.path.basename(url) + ".sparse")
    with open(local, "wb") as f:
        f.truncate(total)
        f.seek(total - len(tail))
        f.write(tail)
    with zipfile.ZipFile(local) as z:
        info = z.getinfo(member)
    # local header (30 bytes + name + extra field; allow 64 KB for the extra field) + data
    start = info.header_offset
    end = min(total - 1, start + 30 + len(info.filename.encode()) + 65536 + info.compress_size)
    part = os.path.join(cache, f"{os.path.basename(url)}.{start}-{end}.part")
    print(f"  fetching {member}: bytes {start:,}-{end:,} ({(end - start + 1) / 1e6:.1f} MB)")
    time.sleep(2)
    get_range(url, start, end, part)
    with open(local, "r+b") as f, open(part, "rb") as src:
        f.seek(start)
        shutil.copyfileobj(src, f)
        f.seek(total - len(tail))
        f.write(tail)  # the tail may overlap the member's range: keep the server's bytes
    return local

R_MOLL = 6378137.0  # ESRI:54009 World Mollweide uses a sphere of the WGS84 semi-major axis


def mollweide_to_lonlat(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inverse spherical Mollweide projection (central meridian 0) -> degrees."""
    theta = np.arcsin(np.clip(y / (R_MOLL * math.sqrt(2)), -1, 1))
    lat = np.arcsin((2 * theta + np.sin(2 * theta)) / math.pi)
    lon = math.pi * x / (2 * R_MOLL * math.sqrt(2) * np.cos(theta))
    return np.degrees(lon), np.degrees(lat)


def read_pakistan(gpath: str) -> pd.DataFrame | None:
    con = sqlite3.connect(f"file:{gpath}?mode=ro", uri=True)
    layers = [r[0] for r in con.execute(
        "SELECT table_name FROM gpkg_contents WHERE data_type='features' ORDER BY table_name")]
    print(f"{len(layers)} layers in the GeoPackage")
    wanted = {src for src, *_ in COLUMNS} | set(CHECK_ONLY)
    frames = []
    for layer in layers:
        cols = [r[1] for r in con.execute(f'PRAGMA table_info("{layer}")')]
        if "GC_CNT_GAD_2025" not in cols:
            continue
        take = [c for c in cols if c in wanted]
        if not take:
            continue
        sel = ", ".join(f'"{c}"' for c in ["ID_UC_G0"] + take)
        part = pd.read_sql_query(
            f'SELECT {sel} FROM "{layer}" WHERE "GC_CNT_GAD_2025" = ?', con, params=(COUNTRY,))
        frames.append(part.set_index("ID_UC_G0"))
        wanted -= set(take)
    cent = pd.read_sql_query(
        'SELECT "ID_UC_G0", "GC_UCC_LON_2025", "GC_UCC_LAT_2025" FROM "UC_centroids"', con
    ).set_index("ID_UC_G0")
    con.close()
    if wanted:
        print(f"Attributes not found in the GeoPackage: {sorted(wanted)}")
        return None

    raw = pd.concat(frames, axis=1, join="outer")
    if len(raw) != N_EXPECTED or not raw.index.is_unique:
        print(f"Expected {N_EXPECTED} unique Pakistan urban centres, got {len(raw)}")
        return None

    out = pd.DataFrame(index=raw.index)
    for src, dst, mult, dec in COLUMNS:
        s = raw[src]
        if mult is None:
            out[dst] = s
            continue
        s = pd.to_numeric(s, errors="coerce") * mult
        out[dst] = s.round(dec).astype("Int64") if dec == 0 else s.round(dec)
    out["koppen_class"] = pd.to_numeric(out["koppen_class"], errors="coerce").map(KOPPEN)
    if out["koppen_class"].isna().any():
        print("Unknown Koppen-Geiger class numbers")
        return None

    # UC_centroids stores Mollweide metres (despite the LON/LAT names); convert to WGS84
    c = cent.reindex(out.index)
    lon, lat = mollweide_to_lonlat(c["GC_UCC_LON_2025"].to_numpy(float),
                                   c["GC_UCC_LAT_2025"].to_numpy(float))
    out["latitude"], out["longitude"] = np.round(lat, 4), np.round(lon, 4)
    if not (out["latitude"].between(23.5, 37.5).all() and out["longitude"].between(60.5, 78).all()):
        print("Centroids fall outside Pakistan's bounding box")
        return None

    growth = 100 * (raw["GH_POP_TOT_2020"] / raw["GH_POP_TOT_2000"] - 1)
    out["pop_growth_2000_2020_pct"] = growth.round(3)
    # UCDB's own growth rate is ln(P2020 / P2000) / 20; it must agree with ours
    pgr = np.log1p(growth / 100) / 20
    if not np.allclose(pgr, raw["SD_LUE_PGR_2000_2020"], atol=1e-5):
        print("pop_growth_2000_2020_pct disagrees with SD_LUE_PGR_2000_2020")
        return None

    out = out.reset_index().rename(columns={"ID_UC_G0": "ucdb_id"})
    out["ucdb_id"] = out["ucdb_id"].astype("int64")
    out = out[ORDER].sort_values("pop_2020", ascending=False, kind="mergesort")
    return out.reset_index(drop=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "pak_urban_centres"))
    ap.add_argument("--keep-cache", action="store_true",
                    help="keep the downloaded bytes (otherwise deleted after the build)")
    args = ap.parse_args()

    notice = " ".join(fetch(COPYRIGHT_URL).decode("utf-8", "replace").split())
    if "Creative Commons Attribution 4.0 International (CC BY 4.0)" not in notice:
        print(f"Licence notice changed; refusing to build:\n{notice}")
        return 1
    print(f"Licence notice OK: CC BY 4.0 ({COPYRIGHT_URL})")
    time.sleep(2)

    os.makedirs(args.cache, exist_ok=True)
    print(f"Downloading the GeoPackage from {ZIP_URL}\n  cache: {args.cache}")
    zpath = fetch_zip_member(ZIP_URL, GPKG_NAME, args.cache)

    work = tempfile.mkdtemp(prefix="extract_", dir=args.cache)
    try:
        with zipfile.ZipFile(zpath) as z:
            gpath = z.extract(GPKG_NAME, work)  # zipfile verifies the member's CRC-32
        df = read_pakistan(gpath)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if df is None:
        return 1
    if not args.keep_cache:
        for f in os.listdir(args.cache):  # only the files this script created
            if f.startswith(ZIP_NAME):
                os.remove(os.path.join(args.cache, f))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    summarize(df)
    return 0


def summarize(df: pd.DataFrame) -> None:
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    for c in ["pop_1975", "pop_2000", "pop_2020", "pop_2030_proj", "area_km2", "built_up_2020_km2"]:
        print(f"  sum {c}: {df[c].sum():,.0f}")
    print("Largest urban centres by 2020 population:")
    print(df[["ucdb_id", "name", "latitude", "longitude", "pop_2020", "area_km2"]]
          .head(10).to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
