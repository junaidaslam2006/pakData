# Using pakdata from anywhere

Every pakdata dataset can be loaded without installing pakdata, from almost any tool.
The examples use `pak_census_districts`; swap in any dataset name:

`pak_weather` · `pak_air_quality` · `pak_census_districts` · `pak_economy` · `pak_crops` · `pak_earthquakes` · `pak_floods_2022` · `pak_cities`

Methods marked ✅ were tested end to end on 2026-11-30.

## Python

```python
# ✅ pakdata itself: scikit-learn style, works offline after install
#    pip install pakdata
from pakdata import load_pak_census_districts
X, y = load_pak_census_districts(return_X_y=True)

# ✅ scikit-learn only (OpenML; 6 of 8 datasets, IDs in the README)
from sklearn.datasets import fetch_openml
census = fetch_openml(data_id=48264, as_frame=True)

# ✅ Hugging Face datasets
from datasets import load_dataset
ds = load_dataset("junaid008/pak_census_districts", split="train")

# ✅ PyTorch
import torch
tds = ds.with_format("torch", columns=["literacy_rate_pct", "urban_pct"])
loader = torch.utils.data.DataLoader(tds, batch_size=32)

# ✅ pandas, straight from Hugging Face (Parquet) or GitHub (CSV)
import pandas as pd
df = pd.read_parquet("hf://datasets/junaid008/pak_census_districts/data/train.parquet")
df = pd.read_csv("https://raw.githubusercontent.com/junaidaslam2006/pakData/main/pakdata/data/pak_census_districts.csv.gz")

# ✅ Polars
import polars as pl
df = pl.read_parquet("hf://datasets/junaid008/pak_census_districts/data/train.parquet")

# ✅ DuckDB (SQL)
import duckdb
duckdb.sql("""
    SELECT province, round(avg(literacy_rate_pct), 1) AS literacy
    FROM 'hf://datasets/junaid008/pak_census_districts/data/train.parquet'
    GROUP BY province ORDER BY literacy DESC
""").show()
```

## JavaScript / web / mobile

```js
// ✅ JSON rows API (no key needed); paginate with offset/length (max 100 per call)
const url = "https://datasets-server.huggingface.co/rows?dataset=junaid008/pak_census_districts"
          + "&config=default&split=train&offset=0&length=100";
const { rows } = await (await fetch(url)).json();
console.log(rows[0].row.district, rows[0].row.literacy_rate_pct);
```

## Plain CSV: Excel, Google Sheets, R, Julia, MATLAB, SPSS, Power BI…

Each dataset has a plain CSV link:

```
https://huggingface.co/datasets/junaid008/<dataset>/resolve/main/csv/<dataset>.csv
```

- **Excel:** Data → From Web → paste the link.
- **Google Sheets:** `=IMPORTDATA("<link>")` (for the smaller datasets).
- **R:** `df <- read.csv("<link>")`
- **Julia:** `using CSV, DataFrames, Downloads; df = CSV.read(Downloads.download("<link>"), DataFrame)`
- **MATLAB:** `T = readtable(websave("data.csv", "<link>"));`

## Browse without code

- Hugging Face online viewer with search, filters and column statistics: https://huggingface.co/datasets/junaid008/pak_census_districts
- Kaggle (notebooks, CSV download): https://www.kaggle.com/junaidaslam00/datasets
