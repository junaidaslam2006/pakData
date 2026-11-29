from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_weather",
    title="Daily weather (ERA5 reanalysis) for 16 Pakistani cities, 2016-2025",
    task="regression",
    default_target="temp_max_c",
    source="Open-Meteo Historical Weather API (ERA5 reanalysis, Copernicus C3S / ECMWF)",
    license="CC BY 4.0",
    version="2026.11",
    exclude_from_features=(
        "date",
        # other temperature columns: near-duplicates of the target
        "temp_min_c",
        "temp_mean_c",
        "apparent_temp_max_c",
        # FAO-56 Penman-Monteith ET0 is computed directly from Tmax/Tmin
        "et0_mm",
        # grid-cell coordinates duplicate latitude/longitude
        "grid_latitude",
        "grid_longitude",
    ),
    parse_dates=("date",),
    categorical=("city", "province"),
    citation=(
        "Weather data by Open-Meteo.com (https://open-meteo.com/), licensed under "
        "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
        "Zippenfenig, P. (2023). Open-Meteo.com Weather API [Computer software]. Zenodo. "
        "https://doi.org/10.5281/ZENODO.7970649. "
        "Underlying data: Hersbach, H., Bell, B., Berrisford, P., et al. (2023). ERA5 hourly "
        "data on single levels from 1940 to present. Copernicus Climate Change Service (C3S) "
        "Climate Data Store (CDS). https://doi.org/10.24381/cds.adbb2d47. "
        "Contains modified Copernicus Climate Change Service information 2026. "
        "Changes: selected cities/variables, renamed columns, sunshine duration converted "
        "from seconds to hours, added date parts and province labels."
    ),
)

load_pak_weather = make_loader(INFO)
