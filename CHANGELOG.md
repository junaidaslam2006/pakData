# Changelog

## 0.1.2 (2026-12-02)

Fixes found after launch: the datasets now fit together. No measured value changed.

- **Floods join the census.** New column `census_district` in `pak_floods_2022` gives the
  census spelling of each district (UNOSAT and PBS name 16 districts differently, e.g.
  "D. I. Khan" / "Dera Ismail Khan", plus Shaheed Sikandarabad, the former name of Surab), so `census.merge(floods, left_on="district",
  right_on="census_district")` matches 135 of 136 districts. The data card explains the one
  that cannot match (Keamari), Lehri, and boundary differences.
- **One spelling for every province** in every dataset: "Azad Jammu and Kashmir" (was
  "Azad Kashmir" in `pak_floods_2022` and `pak_cities`) and "Islamabad Capital Territory"
  (was "Islamabad" in `pak_air_quality`). A new test keeps it that way.
- **Classification targets list their classes.** For a text target, e.g.
  `load_pak_cities(target="province")`, `target_names` now lists the classes (like
  `sklearn.datasets.load_iris`). New `target_column` always gives the column name.
- Every `province` column now has the same categorical dtype (all 7 names, alphabetical), so
  province columns from different datasets compare and concatenate cleanly.
- `target_names` changed meaning only for text/categorical targets; use `target_column`
  for the column name. Numeric targets are unchanged.
- Data cards explain how to combine datasets: earthquake times (UTC) with daily dates, and
  the overlapping weather columns of `pak_weather` and `pak_air_quality`.
- Website: the data explorer is regenerated from 0.1.2 (`scripts/build_explorer.py`, new).
- `pak_cities` data card: join other datasets on `ascii_name` (plain spelling such as
  "Muzaffarabad"), not `name` (which keeps accents).
- Build scripts updated so a fresh rebuild produces exactly these files.
- OpenML links removed for now: OpenML lost every dataset uploaded after 9 November 2026,
  including the pakdata copies (IDs 48264-48268, 48270). They will be re-uploaded when
  OpenML accepts uploads again.
- Kaggle copies of the three changed datasets updated to 0.1.2.

## 0.1.1 (2026-11-30)

No data changes; the datasets are the same 2026.11 snapshot as 0.1.0.

- PyPI page now links to the GitHub repository and issue tracker.
- README lists every place the datasets are published: Hugging Face, Kaggle and OpenML
  (with a `sklearn.datasets.fetch_openml` example and the OpenML IDs).
- Added `CITATION.cff` so the project can be cited (GitHub "Cite this repository", Zenodo DOI).
- Added publishing scripts for Hugging Face, Kaggle and OpenML (`scripts/publish_*.py`).
- Tests now run automatically on GitHub for every change (Linux, Windows, macOS; Python 3.10 and 3.13).
- New releases are published to PyPI automatically from GitHub releases (trusted publishing).

## 0.1.0 (2026-11-29)

First release: 8 real, openly licensed Pakistani datasets with a scikit-learn style API
(`pak_weather`, `pak_air_quality`, `pak_census_districts`, `pak_economy`, `pak_crops`,
`pak_earthquakes`, `pak_floods_2022`, `pak_cities`), each with a reproducible build script,
data card and tests.
