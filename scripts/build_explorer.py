"""Export every pakdata dataset to JSON for the website's data explorer.

    python scripts/build_explorer.py

Writes docs/explorer/data/<name>.json (one row array per line) and docs/explorer/meta.json.
Run it whenever a dataset changes, together with scripts/build_site.py.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pakdata  # noqa: E402
from pakdata._base import _LOADERS, _REGISTRY  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "explorer"
(OUT / "data").mkdir(exist_ok=True)

PRESETS = {
    "pak_weather": {"kind": "line", "x": "month", "y": "temp_max_c", "series": "city",
                    "pick": ["Karachi", "Lahore", "Peshawar", "Quetta", "Islamabad", "Skardu"],
                    "caption": "Average daily maximum temperature by month, 2016-2025"},
    "pak_air_quality": {"kind": "line", "x": "date:ym", "y": "pm2_5_ugm3", "series": "city",
                        "pick": ["Lahore", "Peshawar", "Karachi", "Islamabad"],
                        "caption": "Monthly average PM2.5 (ug/m3). Lahore's winter smog peaks every November"},
    "pak_census_districts": {"kind": "scatter", "x": "hh_internet_pct", "y": "literacy_rate_pct", "series": "province",
                             "caption": "Each dot is a district: household internet access vs literacy"},
    "pak_economy": {"kind": "line", "x": "year", "y": "gdp_growth_pct",
                    "caption": "Pakistan GDP growth per year (%)"},
    "pak_crops": {"kind": "line", "x": "year", "y": "yield_kg_per_ha", "series": "crop",
                  "pick": ["Wheat", "Rice", "Maize (corn)", "Seed cotton, unginned"],
                  "caption": "Crop yield (kg per hectare), 1961-2024"},
    "pak_earthquakes": {"kind": "scatter", "x": "longitude", "y": "latitude", "series": "in_pakistan", "size": "mag",
                        "caption": "Every M4+ earthquake since 1973, plotted by location; dot size shows magnitude"},
    "pak_floods_2022": {"kind": "bar", "x": "district", "y": "flood_extent_aug01_31_km2", "top": 15,
                        "caption": "Districts with the largest flooded area in August 2022 (km2)"},
    "pak_cities": {"kind": "scatter", "x": "longitude", "y": "latitude", "series": "province", "size": "log_population",
                   "caption": "Populated places, plotted by location and coloured by province"},
}


def clean(v):
    if v is None:
        return None
    if isinstance(v, (float, np.floating)):
        if math.isnan(v):
            return None
        return round(float(v), 4)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d %H:%M:%S") if (v.hour or v.minute or v.second) else v.strftime("%Y-%m-%d")
    if pd.isna(v):
        return None
    return str(v) if not isinstance(v, (int, float, str)) else v


def column_stats(s: pd.Series):
    st = {"missing": int(s.isna().sum())}
    if pd.api.types.is_bool_dtype(s):
        st["type"] = "boolean"
        st["top"] = [[str(k), int(c)] for k, c in s.value_counts().head(8).items()]
    elif pd.api.types.is_numeric_dtype(s):
        x = s.dropna().astype(float)
        st["type"] = "number"
        if len(x):
            st.update(min=float(x.min()), max=float(x.max()), mean=float(x.mean()), median=float(x.median()))
            counts, edges = np.histogram(x, bins=24)
            st["hist"] = [int(c) for c in counts]
            st["edges"] = [float(edges[0]), float(edges[-1])]
    elif pd.api.types.is_datetime64_any_dtype(s):
        st["type"] = "date"
        st["min"], st["max"] = clean(s.min()), clean(s.max())
    else:
        st["type"] = "text"
        st["unique"] = int(s.nunique())
        st["top"] = [[str(k), int(c)] for k, c in s.astype(str).value_counts().head(8).items()]
    return st


meta = []
for name in sorted(_LOADERS):
    b = _LOADERS[name](as_frame=True)
    info = _REGISTRY[name]
    df = b.frame
    cols = list(df.columns)
    rows = [[clean(v) for v in r] for r in df.itertuples(index=False, name=None)]
    with open(OUT / "data" / f"{name}.json", "w", encoding="utf-8") as f:
        f.write('{"columns":' + json.dumps(cols) + ',"rows":[\n')
        f.write(",\n".join(json.dumps(r, separators=(",", ":")) for r in rows))
        f.write("\n]}")
    meta.append({
        "name": name,
        "title": info.title,
        "task": info.task,
        "target": info.default_target,
        "features": b.feature_names,
        "excluded": [c for c in cols if c not in b.feature_names and c != info.default_target],
        "source": info.source,
        "license": info.license,
        "version": info.version,
        "citation": info.citation,
        "descr": b.DESCR,
        "n_rows": len(df),
        "columns": [{"name": c, **column_stats(df[c])} for c in cols],
        "chart": PRESETS.get(name),
    })
    print(f"{name}: {len(df)} rows, {(OUT / 'data' / f'{name}.json').stat().st_size / 1e6:.1f} MB")

with open(OUT / "meta.json", "w", encoding="utf-8") as f:
    json.dump({"version": pakdata.__version__, "datasets": meta}, f, ensure_ascii=False)
print("meta.json", (OUT / "meta.json").stat().st_size / 1e3, "KB")
