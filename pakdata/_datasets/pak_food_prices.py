from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_food_prices",
    title=(
        "Pakistan monthly retail food and fuel prices (WFP), 18 commodities in 5 cities, "
        "2004-01 to 2026-10"
    ),
    task="regression",
    default_target="price_pkr",
    source=(
        "World Food Programme (WFP) VAM food price database, 'Pakistan - Food Prices', via "
        "HDX (underlying sources: FAO FPMA/GIEWS and Pakistan Bureau of Statistics)"
    ),
    license="CC BY 3.0 IGO",
    version="2026.12",
    # date: raw date (year and month are the features). price_usd is the target
    # converted at WFP's exchange rate, so it leaks the target.
    exclude_from_features=("date", "price_usd"),
    parse_dates=("date",),
    categorical=("province", "city", "category", "commodity", "unit"),
    citation=(
        "World Food Programme (WFP). Pakistan - Food Prices (WFP VAM food price database; "
        "sources: FAO FPMA/GIEWS, Pakistan Bureau of Statistics). Humanitarian Data "
        "Exchange: https://data.humdata.org/dataset/wfp-food-prices-for-pakistan, "
        "retrieved 2026-12-08. Licence: Creative Commons Attribution for "
        "Intergovernmental Organisations 3.0 (CC BY-IGO 3.0), "
        "http://creativecommons.org/licenses/by/3.0/igo/legalcode. Changes: province "
        "names standardised, columns renamed, year/month added, constant and identifier "
        "columns dropped (pakdata snapshot 2026.12). WFP does not endorse this version."
    ),
)

load_pak_food_prices = make_loader(INFO)
