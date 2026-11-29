from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_crops",
    title="Pakistan crop statistics: area, production and yield of 79 crops, 1961-2024 (FAOSTAT)",
    task="regression",
    default_target="yield_kg_per_ha",
    source="FAO (FAOSTAT, Production: Crops and livestock products, QCL)",
    license="CC BY 4.0 (FAO Statistical Database Terms of Use)",
    version="2026.11",
    # fao_item_code is an id duplicating `crop`; production_tonnes = yield * area
    # (direct leakage of the default target); the flags of production and yield
    # describe the target itself.
    exclude_from_features=("fao_item_code", "production_tonnes", "production_flag", "yield_flag"),
    categorical=("crop", "crop_group", "area_harvested_flag", "production_flag", "yield_flag"),
    citation=(
        "FAO. 2025. FAOSTAT: Production: Crops and livestock products. "
        "Accessed on 29 November 2026. https://www.fao.org/faostat/en/#data/QCL. "
        "Licence: CC-BY-4.0."
    ),
)

load_pak_crops = make_loader(INFO)
