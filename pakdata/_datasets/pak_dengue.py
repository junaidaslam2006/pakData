from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_dengue",
    title=(
        "Pakistan reported dengue cases (OpenDengue V1.3.1): national, province and district "
        "counts by year, month or week, 1994-2025"
    ),
    task="regression",
    default_target="dengue_cases",
    source=(
        "OpenDengue project V1.3.1 (Dengue Mapping and Modelling Group, LSHTM), highest "
        "temporal resolution extract, compiled from Pakistan MoH/NIH and FELTP bulletins, "
        "WHO EMRO bulletins, the WHO Global Dengue Dashboard and published papers"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # district, area_name_source and source_record_id are names/identifiers; the two dates
    # are raw dates (year, month and period_days carry the time information). No column is
    # derived from the target.
    exclude_from_features=(
        "district",
        "area_name_source",
        "period_start_date",
        "period_end_date",
        "source_record_id",
    ),
    parse_dates=("period_start_date", "period_end_date"),
    categorical=(
        "region",
        "spatial_resolution",
        "temporal_resolution",
        "case_definition",
        "source_type",
    ),
    citation=(
        "Clarke J, Lim A, Gupte P, Pigott DM, van Panhuis WG, Brady OJ. A global dataset of "
        "publicly available dengue case count data. Sci Data. 2024 Mar 14;11(1):296. "
        "https://doi.org/10.1038/s41597-024-03120-7. "
        "Clarke J, Lim A, Gupte P, Pigott DM, van Panhuis WG, Brady OJ. OpenDengue: data from "
        "the OpenDengue database. Version [1.3.1]. figshare; 2026. "
        "https://doi.org/10.6084/m9.figshare.24259573. "
        "(c) the OpenDengue project, The Dengue Mapping and Modelling Group, LSHTM, London UK; "
        "content licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), "
        "https://opendengue.org/data.html. Original sources of the Pakistan records: "
        "Pakistan NIH IDSR weekly bulletins, Pakistan FELTP weekly epidemiological reports, "
        "WHO EMRO Pakistan weekly epidemiological bulletins and annual outbreak reports, WHO "
        "Global Dengue Dashboard, and published papers (PMC6003098; Vaccines 12(8):913, 2024; "
        "BMC Public Health doi:10.1186/s12889-020-08846-8); see sourcedata_V1.3.1.csv in the "
        "OpenDengue GitHub repository. Changes: Pakistan rows only, province names harmonised, "
        "columns renamed, month and period_days derived from the dates (pakdata snapshot 2026.12)."
    ),
)

load_pak_dengue = make_loader(INFO)
