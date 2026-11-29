from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_air_quality",
    title="Pakistan daily air quality (modelled, CAMS global) + weather, 10 cities, 2022-08 to 2025-12",
    task="regression",
    default_target="pm2_5_ugm3",
    source=(
        "Open-Meteo Air Quality API (CAMS global atmospheric composition forecasts, "
        "Copernicus/ECMWF) + Open-Meteo Historical Weather API (ERA5/ERA5-Land, Copernicus C3S)"
    ),
    license="CC BY 4.0",
    version="2026.11",
    # date: raw date; pm2_5_max_ugm3 and pm10_ugm3 are near-copies of the PM2.5 target
    # (PM10 includes PM2.5 by definition; the max is taken over the same hourly series).
    exclude_from_features=("date", "pm2_5_max_ugm3", "pm10_ugm3"),
    parse_dates=("date",),
    categorical=("city", "province"),
    citation=(
        "Air quality: Generated using Copernicus Atmosphere Monitoring Service (CAMS) "
        "information [2022-2025] (CAMS global atmospheric composition forecasts, ECMWF), retrieved via "
        "the Open-Meteo Air Quality API. Weather: Hersbach, H. et al. (2018/2023): ERA5 hourly "
        "data on single levels from 1940 to present, Copernicus Climate Change Service (C3S) "
        "Climate Data Store, doi:10.24381/cds.adbb2d47; Munoz Sabater, J. (2019): ERA5-Land "
        "hourly data from 1950 to present, C3S CDS, doi:10.24381/cds.e2161bac; retrieved via the "
        "Open-Meteo Historical Weather API. Coordinates: GeoNames (CC BY 4.0) via Open-Meteo "
        "Geocoding API. Zippenfenig, P. (2023). Open-Meteo.com Weather API [Computer software]. "
        "Zenodo. https://doi.org/10.5281/ZENODO.7970649. Weather data by Open-Meteo.com "
        "(https://open-meteo.com/), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
        "Changes: hourly values aggregated to daily means/max and joined by pakdata. Neither "
        "the European Commission, ECMWF nor Open-Meteo is responsible for any use of this data."
    ),
)

load_pak_air_quality = make_loader(INFO)
