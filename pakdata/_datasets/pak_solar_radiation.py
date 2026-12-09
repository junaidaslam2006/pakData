from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_solar_radiation",
    title=(
        "Pakistan measured solar radiation and weather: daily totals from 9 World Bank/ESMAP "
        "ground stations, 2014-10 to 2017-04"
    ),
    task="regression",
    default_target="ghi_kwh_m2_day",
    source=(
        "World Bank / ESMAP, 'Pakistan - Solar Radiation Measurement Data' (quality-controlled "
        "10-minute station data, measured by CSP Services GmbH), via ENERGYDATA.info"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # host_institution and date are identifiers; qc_comment, n_records and
    # sensor_cleaning_records are QC metadata. ghi_rsi_kwh_m2_day is a second sensor measuring
    # the target itself, dni/dhi are the two components the target is made of
    # (GHI = DNI*cos(zenith) + DHI), and ghi_max_wm2 is the peak of the target's own series.
    exclude_from_features=(
        "host_institution",
        "date",
        "qc_comment",
        "n_records",
        "sensor_cleaning_records",
        "ghi_rsi_kwh_m2_day",
        "dni_kwh_m2_day",
        "dhi_kwh_m2_day",
        "ghi_max_wm2",
    ),
    parse_dates=("date",),
    categorical=("station", "province"),
    citation=(
        "Data obtained from the World Bank via ENERGYDATA.info, under a project funded by the "
        "Energy Sector Management Assistance Program (ESMAP). Pakistan - Solar Radiation "
        "Measurement Data (World Bank Data Catalog dataset 0038550), measurements by CSP "
        "Services GmbH with host institutions NED-UET, MUET, NUST, BUET Khuzdar, UET Lahore, "
        "MNS-UET Multan, UET Peshawar, BUITEMS and Quaid-e-Azam Solar Park: "
        "https://energydata.info/dataset/pakistan-solar-radiation-measurement-data. "
        "Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: "
        "10-minute QC data aggregated to daily totals/means by pakdata, 303 modelled DNI/DHI "
        "records and 13 impossible pressure records set to missing (pakdata snapshot 2026.12)."
    ),
)

load_pak_solar_radiation = make_loader(INFO)
