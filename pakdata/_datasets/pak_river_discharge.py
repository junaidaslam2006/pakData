from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_river_discharge",
    title=(
        "Indus river system daily discharge (modelled, GloFAS v4) at 12 barrages, dams and "
        "gauges, 1997 to 2026-11"
    ),
    task="regression",
    default_target="river_discharge_m3s",
    source=(
        "Copernicus Emergency Management Service (CEMS), Global Flood Awareness System "
        "(GloFAS) v4 river discharge, via the Open-Meteo Flood API"
    ),
    license="CEMS-FLOODS datasets licence (free redistribution with source notice); Open-Meteo CC BY 4.0",
    version="2026.12",
    # date: raw date (year/month/day_of_year are its features). high_flow_p95 is the
    # target thresholded at the site's 95th percentile, so it leaks the target.
    exclude_from_features=("date", "high_flow_p95"),
    parse_dates=("date",),
    categorical=("site", "river", "province", "source_period"),
    citation=(
        "Contains modified Copernicus Emergency Management Service information [2026]. "
        "Global Flood Awareness System (GloFAS) v4 river discharge (reanalysis to July 2022, "
        "then consolidated and forecast-based values), Copernicus Emergency Management "
        "Service, licensed under the CEMS-FLOODS datasets licence "
        "(https://ewds.climate.copernicus.eu/licences/cems-floods). Retrieved via the "
        "Open-Meteo Flood API (https://open-meteo.com/en/docs/flood-api): Zippenfenig, P. "
        "(2023). Open-Meteo.com Weather API [Computer software]. Zenodo. "
        "https://doi.org/10.5281/ZENODO.7970649, licensed CC BY 4.0 "
        "(https://creativecommons.org/licenses/by/4.0/). Changes: 12 grid cells selected, "
        "series from three GloFAS products joined, lagged values and a high-flow flag added, "
        "values rounded (pakdata snapshot 2026.12). Neither the European Commission, ECMWF "
        "nor Open-Meteo is responsible for any use of this data."
    ),
)

load_pak_river_discharge = make_loader(INFO)
