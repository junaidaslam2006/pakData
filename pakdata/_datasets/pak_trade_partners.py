from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_trade_partners",
    title=(
        "Pakistan goods trade by partner country: annual exports and imports in current USD, "
        "228 partners, 1962-2024 (Harvard Growth Lab, SITC Rev. 2)"
    ),
    task="regression",
    default_target="exports_usd",
    source=(
        "The Growth Lab at Harvard University, International Trade Data (SITC, Rev. 2), "
        "Harvard Dataverse doi:10.7910/DVN/H8SFD2 (cleaned UN Comtrade data); partner names "
        "and regions from Growth Lab Classifications Data, doi:10.7910/DVN/3BAL1O"
    ),
    license="CC0 1.0",
    version="2026.12",
    # partner_iso3 / partner_name are identifiers; trade_balance_usd = exports_usd - imports_usd
    # is computed from the default target (leakage).
    exclude_from_features=("partner_iso3", "partner_name", "trade_balance_usd"),
    categorical=("partner_region", "partner_subregion", "partner_income_group"),
    citation=(
        "The Growth Lab at Harvard University (2019). International Trade Data (SITC, Rev. 2). "
        "Harvard Dataverse, https://doi.org/10.7910/DVN/H8SFD2, file sitc_country_country_year.csv "
        "(Dataverse version V18, released 2026-04-22). Partner names and regions: The Growth Lab at Harvard University. "
        "Classifications Data. Harvard Dataverse, https://doi.org/10.7910/DVN/3BAL1O (version V12). "
        "Underlying data: UN Comtrade, cleaned and reconciled by the Growth Lab. Licence: CC0 1.0 "
        "(https://creativecommons.org/publicdomain/zero/1.0/). Changes: subset to Pakistan as "
        "reporter, columns renamed, partner names/regions joined, trade balance added "
        "(pakdata snapshot 2026.12)."
    ),
)

load_pak_trade_partners = make_loader(INFO)
