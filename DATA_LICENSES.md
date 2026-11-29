# Data licenses

The pakdata **source code** is released under the MIT License (see `LICENSE`).
The **data files** in `pakdata/data/` are NOT covered by MIT. Each one keeps the license of its original
source, as listed below. The full attribution text for each is in its data card (`pakdata/descr/<name>.rst`)
and in `load_<name>().citation`.

| File | Source | License | Obligations |
|---|---|---|---|
| `pak_weather.csv.gz` | Open-Meteo Historical Weather API; ERA5 (Copernicus Climate Change Service / ECMWF) | CC BY 4.0 | Attribution; state changes |
| `pak_air_quality.csv.gz` | Open-Meteo Air Quality API; CAMS (Copernicus Atmosphere Monitoring Service); ERA5 | CC BY 4.0 | Attribution; state changes |
| `pak_census_districts.csv.gz` | Pakistan Bureau of Statistics, 7th Population and Housing Census 2023 | PBS open government licence, Tier 1 "Open Aggregate" (reuse with attribution) | Attribution |
| `pak_economy.csv.gz` | World Bank, World Development Indicators | CC BY 4.0 | Attribution |
| `pak_crops.csv.gz` | FAO, FAOSTAT Crops and livestock products (QCL) | CC BY 4.0 + FAO database terms of use | Attribution; no implied FAO endorsement |
| `pak_earthquakes.csv.gz` | U.S. Geological Survey, ANSS ComCat | U.S. Public Domain | Credit requested ("courtesy of the U.S. Geological Survey") |
| `pak_floods_2022.csv.gz` | UNOSAT (UNITAR), via the Humanitarian Data Exchange | **CC BY-SA 4.0** | Attribution; **share-alike** for redistributed or modified copies of this file |
| `pak_cities.csv.gz` | GeoNames | CC BY 4.0 | Attribution |

Data values have been cleaned and reshaped by the build scripts in `scripts/`, but they have not been altered.
Each data card describes the changes, such as unit conversions, aggregation and dropped rows.
