from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_economy",
    title="Pakistan economy and society: annual World Bank WDI indicators, 1960-2025",
    task="time-series",
    default_target="gdp_growth_pct",
    source="World Bank (World Development Indicators, API source 2)",
    license="CC BY 4.0",
    version="2026.11",
    # Columns that mechanically encode the same year's real GDP growth
    # (levels whose year-on-year change *is* the target, or growth rates
    # derived from the same national-accounts series). Kept in `frame`.
    exclude_from_features=(
        "gdp_constant_2015_usd",
        "gdp_per_capita_constant_2015_usd",
        "gdp_per_capita_growth_pct",
        "gdp_current_usd",
        "gdp_per_capita_current_usd",
        "gni_per_capita_atlas_current_usd",
    ),
    parse_dates=(),
    categorical=(),
    citation=(
        "World Bank, World Development Indicators (WDI), Pakistan (PAK), "
        "https://data.worldbank.org/ , retrieved 2026-11-29 via "
        "https://api.worldbank.org/v2 (WDI last updated 2026-11-11). "
        "Licensed under CC BY 4.0 (https://datacatalog.worldbank.org/public-licenses#cc-by). "
        "Changes: indicators selected, renamed to snake_case and pivoted to one row per year by pakdata. "
        "Unemployment and labour-force participation are modeled ILO estimates; "
        "CO2 emissions come from EDGAR via WDI."
    ),
)

load_pak_economy = make_loader(INFO)
