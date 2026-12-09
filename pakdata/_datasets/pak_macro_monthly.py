from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_macro_monthly",
    title=(
        "Pakistan monthly macro indicators: CPI inflation, PKR/USD, effective exchange "
        "rates, stock market, trade, reserves, industrial production (World Bank GEM), 1990-2026"
    ),
    task="time-series",
    default_target="cpi_inflation_yoy_sa_pct",
    source="World Bank, Global Economic Monitor (GEM), World Bank Indicators API source 15",
    license="CC BY 4.0",
    version="2026.12",
    # month: raw date (year and month_of_year carry it as numbers).
    # cpi_index and cpi_sa_index: the target is the 12-month % change of cpi_sa_index,
    # so both CPI levels leak it. core_cpi_index is a sub-index of the same CPI.
    exclude_from_features=("month", "cpi_index", "cpi_sa_index", "core_cpi_index"),
    parse_dates=("month",),
    categorical=(),
    citation=(
        "World Bank, Global Economic Monitor (GEM), Pakistan (PAK), monthly series, "
        "https://datacatalog.worldbank.org/search/dataset/0037798/Global-Economic-Monitor , "
        "retrieved 2026-12-08 via https://api.worldbank.org/v2 (source 15, GEM last updated "
        "2026-12-03). Series are World Bank staff calculations based on Datastream and IMF "
        "International Financial Statistics data. Licensed under CC BY 4.0 "
        "(https://creativecommons.org/licenses/by/4.0/). Changes: 20 monthly series selected, "
        "renamed to snake_case, pivoted to one row per month and rounded to 6 decimals by "
        "pakdata (snapshot 2026.12)."
    ),
)

load_pak_macro_monthly = make_loader(INFO)
