from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_health_indicators",
    title=(
        "Pakistan health indicators: 52 WHO Global Health Observatory series "
        "(mortality, nutrition, disease, immunization, health system), one row per year, 2000-2025"
    ),
    task="regression",
    default_target="life_expectancy_at_birth_years",
    source=(
        "World Health Organization, Global Health Observatory (GHO) OData API "
        "(https://ghoapi.azureedge.net/api/), country PAK"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # The five excluded columns come out of the same WHO Global Health Estimates life
    # table as the target (sex-specific life expectancy, healthy life expectancy, life
    # expectancy at 60, adult mortality 45q15), so they would leak it. year stays in as
    # a feature, as in pak_economy.
    exclude_from_features=(
        "life_expectancy_at_birth_female_years",
        "life_expectancy_at_birth_male_years",
        "healthy_life_expectancy_at_birth_years",
        "life_expectancy_at_60_years",
        "adult_mortality_15_60_per_1000",
    ),
    citation=(
        "World Health Organization 2026 data.who.int, Global Health Observatory (GHO) data "
        "for Pakistan [indicators: WHOSIS_000001, WHOSIS_000002, WHOSIS_000015, WHOSIS_000004, "
        "MDG_0000000007, MDG_0000000001, WHOSIS_000003, MDG_0000000026, MDG_0000000025, "
        "MDG_0000000003, MDG_0000000020, MDG_0000000017, MALARIA_EST_INCIDENCE, NUTSTUNTINGPREV, "
        "NUTOVERWEIGHTPREV, NUTRITION_ANAEMIA_CHILDREN_PREV, NUTRITION_ANAEMIA_REPRODUCTIVEAGE_PREV, "
        "NCD_BMI_30A, NCD_DIABETES_PREVALENCE_AGESTD, BP_04, M_Est_tob_curr_std, NCD_PAA, "
        "NCDMORT3070, MH_12, RS_198, SDGPM25, WHS3_49, VACCINEPREVENTABLE_WILDPOLIO, WHS3_62, "
        "WHS3_41, WHS3_43, WHS3_56, WHS4_543, VACCINECOVERAGE_DTP1, WHS4_100, WHS8_110, MCV2, "
        "WHS4_117, PCV3, ROTAC, GHED_CHE_pc_US_SHA2011, GHED_CHEGDP_SHA2011, GHED_OOPSCHE_SHA2011, "
        "GHED_GGHE-DCHE_SHA2011, HWF_0001, HWF_0006, UHC_INDEX_REPORTED, WSH_WATER_BASIC, "
        "WSH_SANITATION_BASIC, WSH_SANITATION_OD] [Indicator]. "
        "https://www.who.int/data/gho (Accessed on 2026-12-08), via the GHO OData API "
        "https://ghoapi.azureedge.net/api/. Several series are joint inter-agency estimates "
        "published in the GHO: UN IGME (child mortality), MMEIG (maternal mortality), "
        "UNICEF/WHO/World Bank Joint Child Malnutrition Estimates (stunting, overweight), "
        "WHO/UNICEF Estimates of National Immunization Coverage (WUENIC), WHO/UNICEF Joint "
        "Monitoring Programme (water, sanitation), Global Polio Eradication Initiative (wild "
        "poliovirus cases). Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) "
        "with WHO's additional terms "
        "(https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions). "
        "WHO does not endorse pakdata or any use of this data. Changes: 52 indicators selected "
        "(both sexes / national total), renamed to snake_case, restricted to 2000-2025, "
        "pivoted to one row per year and rounded to 4 decimals by pakdata (snapshot 2026.12)."
    ),
)

load_pak_health_indicators = make_loader(INFO)
