from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_population_projections",
    title=(
        "Pakistan demographic indicators by year, 1950-2023 estimates and 2024-2100 "
        "medium-variant projections (UN World Population Prospects 2024)"
    ),
    task="regression",
    default_target="tfr_births_per_woman",
    source=(
        "United Nations, Department of Economic and Social Affairs, Population Division: "
        "World Population Prospects 2024, demographic indicators, medium variant"
    ),
    license="CC BY 3.0 IGO",
    version="2026.12",
    # year: the row identifier (raw date). The other columns are computed from births, i.e.
    # from the fertility the default target measures: NRR is TFR times female share and
    # survival; births, CBR and births to mothers 15-19 follow from the same age-specific
    # fertility rates; natural change, population change, growth rate and doubling time add
    # births; surviving births, infant deaths and under-5 deaths are births times a rate
    # (so births = infant_deaths / IMR). population_jan1 goes too: with population_jul1,
    # deaths and net migration it gives births exactly,
    # births = 2 * (jul1 - jan1) + deaths - net_migration, and births / jul1 is the CBR.
    exclude_from_features=(
        "year",
        "population_jan1_thousands",
        "nrr_daughters_per_woman",
        "births_thousands",
        "births_mothers_15_19_thousands",
        "crude_birth_rate_per_1000",
        "natural_change_thousands",
        "natural_change_rate_per_1000",
        "population_change_thousands",
        "population_growth_rate_pct",
        "doubling_time_years",
        "births_surviving_age1_thousands",
        "infant_deaths_thousands",
        "under5_deaths_thousands",
    ),
    citation=(
        "United Nations, Department of Economic and Social Affairs, Population Division "
        "(2024). World Population Prospects 2024, Online Edition. Demographic indicators, "
        "medium variant (WPP2024_Demographic_Indicators_Medium.csv.gz), "
        "https://population.un.org/wpp/. Copyright 2024 United Nations, DESA, Population "
        "Division. Licensed under Creative Commons CC BY 3.0 IGO "
        "(http://creativecommons.org/licenses/by/3.0/igo). Changes: subset to Pakistan and "
        "1950-2100, columns renamed, is_projection flag added (pakdata snapshot 2026.12)."
    ),
)

load_pak_population_projections = make_loader(INFO)
