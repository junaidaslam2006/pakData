# Changelog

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
