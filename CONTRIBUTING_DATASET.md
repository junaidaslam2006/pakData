# Adding a dataset to pakdata

Every dataset is **real data from a named source**: a public publisher, or (for data the
author contributes) a clearly described own collection, with any AI assistance stated in the
data card. Never invent values or interpolate silently. If a value is missing at the source, leave it missing
(empty cell) and say so in the data card.

For a dataset called `<name>` (always prefixed `pak_`, e.g. `pak_weather`) add exactly these files:

| File | Purpose |
|---|---|
| `scripts/build_<name>.py` | Reproducible build: downloads from the original source, cleans, writes the CSV. Uses only stdlib + numpy + pandas. Polite to servers (sleep between requests, timeouts, retries). Deterministic output (sorted rows, fixed column order). Prints a short summary. Run from the repo root: `python scripts/build_<name>.py`. |
| `pakdata/data/<name>.csv.gz` | The snapshot the build script produced. Keep it under ~3 MB. |
| `pakdata/descr/<name>.rst` | The data card (template below). |
| `pakdata/_datasets/<name>.py` | Registers the loader (template below). |
| `tests/test_<name>.py` | pytest tests (template below). |

## Loader module template

```python
from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_example",
    title="Example: what it is, where, when",
    task="regression",                 # or classification / time-series / clustering
    default_target="some_numeric_col",
    source="Organisation (dataset/product name)",
    license="CC BY 4.0",
    version="2026.11",                 # snapshot month
    exclude_from_features=("date",),   # ids, raw dates, and any column that leaks the target
    parse_dates=("date",),
    categorical=("city", "province"),
    citation="Full attribution string required by the source license.",
)

load_pak_example = make_loader(INFO)
```

## Data card template (`pakdata/descr/<name>.rst`)

```
.. _pak_example_dataset:

<Title>
-------

**Data Set Characteristics:**

:Number of Instances: ...
:Number of Attributes: ... (features) + target
:Default target: ``col`` (unit)
:Time coverage: ...
:Geographic coverage: ...
:Source: <organisation, product, URL>
:License: <license + URL>
:Snapshot: 2026.11 (retrieved 2026-11-29)

**Columns:**

- ``col`` (unit): meaning
...

**How it was built:** steps, filters, joins, aggregations.

**Caveats and known biases:** e.g. modelled vs measured data, coverage gaps, missing values.

**Suggested tasks:** 2-4 concrete beginner and intermediate ML exercises.

**Citation / attribution:** exact text.
```

## Test template

```python
import numpy as np
import pandas as pd
from pakdata import load_pak_example

def test_shapes_and_types():
    b = load_pak_example(as_frame=True)
    assert len(b.frame) > 100
    assert b.target.name == "some_numeric_col"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["some_numeric_col"]
    assert "License" in b.DESCR

def test_return_X_y_numpy_when_possible():
    X, y = load_pak_example(return_X_y=True, as_frame=False)
    assert len(X) == len(y)

def test_values_plausible():
    df = load_pak_example(as_frame=True).frame
    # physical / logical range checks specific to this data
```

## Rules for targets and features

- The default target must be a meaningful, numeric column for regression (or an integer/category for classification).
- Put identifiers, raw date columns, and any column that is a direct function of the target into `exclude_from_features`.
- Keep derived date parts as useful numeric features where relevant (`year`, `month`, `day_of_year`).
- Columns use `snake_case` with units in the name where possible (`temp_max_c`, `precip_mm`, `gdp_usd`).
