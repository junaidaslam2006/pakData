from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_disaster_displacement",
    title=(
        "Pakistan disaster displacement events (floods, storms, earthquakes, ...), "
        "2008-2025 (IDMC Global Internal Displacement Database)"
    ),
    task="regression",
    default_target="new_displacements",
    source=(
        "Internal Displacement Monitoring Centre (IDMC), Global Internal Displacement "
        "Database (GIDD), disaster events for Pakistan, via HDX (idmc-idp-data-pak)"
    ),
    license="CC BY 3.0 IGO",
    version="2026.12",
    # start_date/end_date: raw dates (start_month, duration_days and year carry them);
    # event_name: free text that often states the province and sometimes the size;
    # event_codes: GLIDE/IFRC identifiers; idps_year_end: IDPs still displaced by the event
    # at year end, measured after (and partly from) the same displacement as the target.
    exclude_from_features=(
        "start_date",
        "end_date",
        "event_name",
        "event_codes",
        "idps_year_end",
    ),
    parse_dates=("start_date", "end_date"),
    categorical=(
        "start_date_accuracy",
        "end_date_accuracy",
        "hazard_category",
        "hazard_sub_category",
        "hazard_type",
        "hazard_sub_type_code",
    ),
    citation=(
        "Internal Displacement Monitoring Centre (IDMC). Global Internal Displacement "
        "Database (GIDD): Internal displacements (new displacements) associated with "
        "disasters, Pakistan. https://www.internal-displacement.org/database/displacement-data. "
        "Published by IDMC on the Humanitarian Data Exchange: "
        "https://data.humdata.org/dataset/idmc-idp-data-pak. Licence: Creative Commons "
        "Attribution for Intergovernmental Organisations (CC BY 3.0 IGO, "
        "https://creativecommons.org/licenses/by/3.0/igo/). Changes: constant, empty and "
        "rounded columns dropped, columns renamed, start_month and duration_days derived "
        "(pakdata snapshot 2026.12). IDMC does not endorse pakdata or any use of this data."
    ),
)

load_pak_disaster_displacement = make_loader(INFO)
