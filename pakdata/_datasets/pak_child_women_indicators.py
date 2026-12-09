from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_child_women_indicators",
    title=(
        "Pakistan child and women indicators (UNICEF Data Warehouse): 99 indicators on child "
        "mortality, maternal health, immunization, nutrition, child marriage, education, WASH "
        "and HIV, tidy long format by indicator x year x sex/age/wealth quintile, 1950-2025"
    ),
    task="regression",
    default_target="value",
    source=(
        "UNICEF Data Warehouse SDMX API (https://sdmx.data.unicef.org/), dataflows "
        "UNICEF,CME,1.0 (UN IGME child mortality estimates) and UNICEF,GLOBAL_DATAFLOW,1.0 "
        "(cross-sector indicators), country PAK"
    ),
    license="CC BY 3.0 IGO",
    version="2026.12",
    # indicator is the long name of indicator_code (free text); time_period is the raw
    # period string behind year; data_source is free text. lower_bound and upper_bound are
    # the uncertainty interval of the same estimate as the target value, so they leak it.
    exclude_from_features=(
        "indicator",
        "time_period",
        "lower_bound",
        "upper_bound",
        "data_source",
    ),
    categorical=(
        "indicator_code",
        "theme",
        "estimate_type",
        "sex",
        "age_group",
        "wealth_quintile",
        "unit",
        "obs_status",
    ),
    citation=(
        "UNICEF Data Warehouse, cross-sector indicators (dataflow UNICEF,GLOBAL_DATAFLOW,1.0) "
        "and child mortality (dataflow UNICEF,CME,1.0) for Pakistan, https://data.unicef.org/ "
        "via the SDMX API https://sdmx.data.unicef.org/ (accessed 2026-12-08). Child mortality "
        "estimates: United Nations Inter-agency Group for Child Mortality Estimation (UN IGME: "
        "UNICEF, WHO, World Bank Group, UN DESA Population Division). Other series as credited "
        "by UNICEF per indicator: UN MMEIG (maternal mortality), WHO/UNICEF Estimates of "
        "National Immunization Coverage (WUENIC), UNICEF/WHO/World Bank Joint Child "
        "Malnutrition Estimates, WHO/UNICEF Joint Monitoring Programme (WASH), UN DESA World "
        "Population Prospects, UNAIDS estimates, NCD-RisC, ILO, World Bank, UIS, and the "
        "Pakistan DHS, MICS, PSLM, NNS and LFS household surveys (column data_source). "
        "Licence: Creative Commons Attribution 3.0 IGO "
        "(https://creativecommons.org/licenses/by/3.0/igo/). Changes: 99 indicators selected, "
        "codes mapped to readable labels, values rounded to 4 decimals and both dataflows "
        "combined into one long table by pakdata (snapshot 2026.12). UNICEF does not endorse "
        "pakdata or any use of this data."
    ),
)

load_pak_child_women_indicators = make_loader(INFO)
