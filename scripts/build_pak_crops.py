"""Build pakdata/data/pak_crops.csv.gz from FAOSTAT (QCL: Crops and livestock products).

Source : FAO. FAOSTAT, domain QCL "Production: Crops and livestock products".
         Bulk file for the Asia region (wide format, with flags):
         https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Asia.zip
License: CC BY 4.0 + FAO Statistical Database Terms of Use
         https://www.fao.org/contact-us/terms/db-terms-of-use/en/

The FAOSTAT JSON API now requires an auth token, so the (much smaller than the
All_Data file) Asia bulk zip is downloaded once into a temporary directory,
filtered to Pakistan (FAO area code 165), and deleted afterwards.

Every value in the output comes straight from the FAO file. Nothing is filled,
interpolated or recomputed. The only added column is ``crop_group``, a fixed
pakdata classification of each FAO item (see CROP_GROUP below).

Run from the repo root:  python scripts/build_pak_crops.py
"""

from __future__ import annotations

import io
import os
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile

import pandas as pd

URL = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Asia.zip"
CSV_IN_ZIP = "Production_Crops_Livestock_E_Asia.csv"
OUT = os.path.join("pakdata", "data", "pak_crops.csv.gz")
PAKISTAN = 165
ELEMENTS = {5312: "area_harvested_ha", 5510: "production_tonnes", 5412: "yield_kg_per_ha"}
EXPECTED_UNITS = {5312: "ha", 5510: "t", 5412: "kg/ha"}
FLAG_COL = {
    "area_harvested_ha": "area_harvested_flag",
    "production_tonnes": "production_flag",
    "yield_kg_per_ha": "yield_flag",
}

# pakdata classification of every FAO primary crop item reported for Pakistan.
# It follows FAOSTAT's own commodity aggregates (Cereals, Pulses, Vegetables
# Primary, Fruit Primary, Treenuts, Oilcrops, Fibre crops, Sugar crops,
# Roots and tubers) with a few extra groups for spices and stimulants.
CROP_GROUP = {
    # cereals
    "Wheat": "cereal", "Rice": "cereal", "Maize (corn)": "cereal", "Barley": "cereal",
    "Millet": "cereal", "Sorghum": "cereal",
    # pulses
    "Chick peas, dry": "pulse", "Lentils, dry": "pulse", "Beans, dry": "pulse",
    "Peas, dry": "pulse", "Pigeon peas, dry": "pulse", "Other pulses n.e.c.": "pulse",
    # fibre
    "Seed cotton, unginned": "fibre", "Jute, raw or retted": "fibre",
    "Kenaf, and other textile bast fibres, raw or retted": "fibre",
    # sugar
    "Sugar cane": "sugar", "Sugar beet": "sugar",
    # oilseeds (FAO "Oilcrops")
    "Rape or colza seed": "oilseed", "Sesame seed": "oilseed", "Sunflower seed": "oilseed",
    "Soya beans": "oilseed", "Groundnuts, excluding shelled": "oilseed",
    "Linseed": "oilseed", "Castor oil seeds": "oilseed", "Safflower seed": "oilseed",
    "Hempseed": "oilseed", "Other oil seeds, n.e.c.": "oilseed",
    "Coconuts, in shell": "oilseed", "Olives": "oilseed",
    # roots and tubers
    "Potatoes": "root_tuber", "Sweet potatoes": "root_tuber",
    "Edible roots and tubers with high starch or inulin content, n.e.c., fresh": "root_tuber",
    # vegetables
    "Onions and shallots, dry (excluding dehydrated)": "vegetable", "Tomatoes": "vegetable",
    "Cabbages": "vegetable", "Cauliflowers and broccoli": "vegetable",
    "Carrots and turnips": "vegetable", "Cucumbers and gherkins": "vegetable",
    "Eggplants (aubergines)": "vegetable", "Green garlic": "vegetable",
    "Lettuce and chicory": "vegetable", "Okra": "vegetable", "Other beans, green": "vegetable",
    "Peas, green": "vegetable", "Pumpkins, squash and gourds": "vegetable",
    "Spinach": "vegetable", "Other vegetables, fresh n.e.c.": "vegetable",
    "Cantaloupes and other melons": "vegetable", "Watermelons": "vegetable",
    # fruits
    "Mangoes, guavas and mangosteens": "fruit", "Oranges": "fruit",
    "Tangerines, mandarins, clementines": "fruit", "Lemons and limes": "fruit",
    "Pomelos and grapefruits": "fruit", "Other citrus fruit, n.e.c.": "fruit",
    "Dates": "fruit", "Bananas": "fruit", "Apples": "fruit", "Apricots": "fruit",
    "Cherries": "fruit", "Figs": "fruit", "Grapes": "fruit", "Papayas": "fruit",
    "Peaches and nectarines": "fruit", "Pears": "fruit", "Persimmons": "fruit",
    "Plums and sloes": "fruit", "Strawberries": "fruit",
    "Other berries and fruits of the genus vaccinium n.e.c.": "fruit",
    "Other tropical fruits, n.e.c.": "fruit", "Other fruits, n.e.c.": "fruit",
    # tree nuts
    "Almonds, in shell": "tree_nut", "Pistachios, in shell": "tree_nut",
    "Walnuts, in shell": "tree_nut",
    "Other nuts (excluding wild edible nuts and groundnuts), in shell, n.e.c.": "tree_nut",
    # spices
    "Chillies and peppers, dry (Capsicum spp., Pimenta spp.), raw": "spice",
    "Ginger, raw": "spice", "Other stimulant, spice and aromatic crops, n.e.c.": "spice",
    # stimulants
    "Unmanufactured tobacco": "stimulant",
}

COLUMNS = [
    "crop", "crop_group", "fao_item_code", "year",
    "area_harvested_ha", "area_harvested_flag",
    "production_tonnes", "production_flag",
    "yield_kg_per_ha", "yield_flag",
]


def download(url: str, dest: str, retries: int = 4) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "pakdata-build/0.1 (dataset builder)"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            return
        except Exception as exc:  # network hiccup: back off and retry
            if attempt == retries:
                raise
            wait = 5 * 2 ** (attempt - 1)
            print(f"download failed ({exc}); retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)


def main() -> None:
    tmpdir = tempfile.mkdtemp(prefix="pakdata_fao_")
    zpath = os.path.join(tmpdir, "qcl_asia.zip")
    try:
        print(f"Downloading {URL} ...")
        download(URL, zpath)
        with zipfile.ZipFile(zpath) as z:
            raw = pd.read_csv(io.BytesIO(z.read(CSV_IN_ZIP)), encoding="latin1",
                              dtype={"Item Code (CPC)": str})
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    pk = raw[raw["Area Code"] == PAKISTAN]
    assert (pk["Area"] == "Pakistan").all()
    # Primary crops = items that have an "Area harvested" element; exclude FAO
    # aggregate items (codes >= 1700, CPC codes starting with "F").
    crop_items = set(pk.loc[pk["Element Code"] == 5312, "Item Code"])
    pk = pk[pk["Item Code"].isin(crop_items) & (pk["Item Code"] < 1700)
            & pk["Element Code"].isin(list(ELEMENTS))]
    for code, unit in EXPECTED_UNITS.items():
        units = set(pk.loc[pk["Element Code"] == code, "Unit"])
        assert units == {unit}, (code, units)

    unknown = sorted(set(pk["Item"]) - set(CROP_GROUP))
    if unknown:
        raise SystemExit(f"New FAO items without a crop_group, add them: {unknown}")

    years = sorted(int(c[1:]) for c in pk.columns if c.startswith("Y") and c[1:].isdigit())
    long = []
    for y in years:
        t = pk[["Item", "Item Code", "Item Code (CPC)", "Element Code", f"Y{y}", f"Y{y}F"]].copy()
        t.columns = ["crop", "fao_item_code", "cpc_code", "element", "value", "flag"]
        t = t.drop(columns="cpc_code")
        t["year"] = y
        long.append(t)
    long = pd.concat(long, ignore_index=True)
    long["element"] = long["element"].map(ELEMENTS)

    keys = ["crop", "fao_item_code", "year"]
    wide = long.set_index(keys + ["element"])[["value", "flag"]]
    assert wide.index.is_unique
    wide = wide.unstack("element")
    vals = wide["value"]
    flags = wide["flag"].rename(columns=FLAG_COL)
    df = vals.join(flags, how="outer").reset_index()
    df.columns.name = None
    n_any = int(df[list(ELEMENTS.values())].notna().any(axis=1).sum())
    # Keep only crop-years for which FAO publishes a yield. Rows without a yield
    # are those where FAO reports a zero or missing harvested area (yield is then
    # undefined); they are dropped so the default target has no gaps.
    df = df[df["yield_kg_per_ha"].notna()]
    print(f"crop-years with any value: {n_any}; dropped (no FAO yield): {n_any - len(df)}")
    df["crop_group"] = df["crop"].map(CROP_GROUP)
    df["year"] = df["year"].astype(int)
    df = df[COLUMNS].sort_values(["crop", "year"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{df['crop'].nunique()} crops, years {df['year'].min()}-{df['year'].max()}, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("crop_group counts:", df["crop_group"].value_counts().to_dict())
    print("yield_flag counts:", df["yield_flag"].value_counts(dropna=False).to_dict())
    print("non-null yield:", int(df["yield_kg_per_ha"].notna().sum()),
          "| yield == 0:", int((df["yield_kg_per_ha"] == 0).sum()))


if __name__ == "__main__":
    main()
