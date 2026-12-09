.. _pak_solar_radiation_dataset:

Pakistan measured solar radiation and weather: daily totals from 9 ground stations
-----------------------------------------------------------------------------------

Between 2014 and 2017 the World Bank's Energy Sector Management Assistance Program (ESMAP)
ran nine automated solar measurement stations across Pakistan, from Karachi on the coast
to Quetta at 1,590 m. Every 10 minutes they recorded how much sunlight reached the ground
(global, direct and diffuse irradiance) together with temperature, humidity, wind and air
pressure. These are **measurements, not satellite or model estimates**, which makes them
the reference data that solar maps and solar-farm designs are checked against.
This dataset adds up the published, quality-controlled 10-minute records into one row per
station and day: how many kWh of sunshine fell on one square metre that day, and what the
weather was like.

**Data Set Characteristics:**

:Number of Instances: 7,095 station-days (9 stations; 586 to 926 days each)
:Number of Attributes: 16 features (2 categorical, 14 numeric) + target; the frame has 26 columns
:Default target: ``ghi_kwh_m2_day`` (daily global horizontal irradiation measured by a thermopile pyranometer, kWh/m2)
:Time coverage: 2014-10-18 to 2017-04-30 (start date varies by station: Oct 2014 for Bahawalpur, Islamabad, Lahore and Multan; Apr 2015 for Hyderabad, Karachi and Peshawar; Sep 2015 for Khuzdar and Quetta)
:Geographic coverage: Pakistan, 9 point locations: Punjab (Bahawalpur, Lahore, Multan; 2,770 rows), Sindh (Hyderabad, Karachi; 1,479), Balochistan (Khuzdar, Quetta; 1,177), Islamabad Capital Territory (918), Khyber Pakhtunkhwa (Peshawar; 751). No stations in Gilgit-Baltistan or Azad Jammu and Kashmir.
:Source: World Bank / ESMAP, "Pakistan - Solar Radiation Measurement Data", published on ENERGYDATA.info: https://energydata.info/dataset/pakistan-solar-radiation-measurement-data (CKAN id ``df745222-d876-49d8-8997-2158080b2326``; listed in the World Bank Data Catalog as dataset 0038550: https://datacatalog.worldbank.org/search/dataset/0038550/pakistan-solar-radiation-measurement-data). Files used: the nine ``Solar-Measurements_Pakistan_<City>_WB-ESMAP_QC`` CSVs and the eight ``..._Header`` XLSX files (no header file exists for Bahawalpur). Measurements by CSP Services GmbH.
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ (licence as stated in the dataset's ENERGYDATA.info record and on the World Bank Data Catalog page). Attribution required; the publisher asks to be cited as "Data obtained from the World Bank via ENERGYDATA.info, under a project funded by the Energy Sector Management Assistance Program (ESMAP)". No share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Station and calendar:

- ``station`` (category): city of the station: Bahawalpur, Hyderabad, Islamabad, Karachi, Khuzdar, Lahore, Multan, Peshawar, Quetta
- ``province`` (category): official province/territory name. Mapping: Bahawalpur, Lahore, Multan -> Punjab; Hyderabad, Karachi -> Sindh; Khuzdar, Quetta -> Balochistan; Islamabad -> Islamabad Capital Territory; Peshawar -> Khyber Pakhtunkhwa
- ``host_institution`` (str): university or site hosting the station, from the header file (identifier, not a feature)
- ``station_tier`` (int): 1 = sun tracker with pyrheliometer and shaded pyranometer (Bahawalpur, Islamabad); 2 = thermopile pyranometer plus Rotating Shadowband Irradiometer (the other seven)
- ``latitude``, ``longitude`` (decimal degrees) and ``elevation_m`` (m): from each station's header file. Bahawalpur has no header file: its coordinates (29.325 N, 71.819 E) come from the World Bank abstract of the ESMAP Tier 1 installation report for Quaid-e-Azam Solar Park, and its elevation is missing (NaN).
- ``date`` (date): calendar day, local time (UTC+5, as stated in the header files)
- ``year``, ``month``, ``day_of_year`` (int): taken from ``date``

Daily irradiation (sum of the 144 ten-minute means x 10 min, in kWh per m2 per day):

- ``ghi_kwh_m2_day``: global horizontal irradiation from the thermopile pyranometer (**default target**)
- ``ghi_rsi_kwh_m2_day``: the same quantity from the Rotating Shadowband Irradiometer, a second, cheaper sensor (Tier 2 stations only; NaN for Bahawalpur and Islamabad)
- ``dni_kwh_m2_day``: direct normal irradiation (on a surface facing the sun)
- ``dhi_kwh_m2_day``: diffuse horizontal irradiation (sky light, not direct sun)
- ``ghi_max_wm2`` (W/m2): highest 10-minute GHI of the day

Daily weather (from the same 144 records):

- ``air_temp_mean_c``, ``air_temp_min_c``, ``air_temp_max_c`` (deg C, 2 m): mean, min and max of the 10-minute means
- ``rel_humidity_mean_pct`` (%): mean relative humidity at 2 m
- ``wind_speed_mean_ms`` (m/s): mean wind speed at 10 m
- ``wind_gust_max_ms`` (m/s): highest gust of the day
- ``pressure_mean_hpa`` (hPa): mean barometric pressure at station height (not reduced to sea level, so it mostly reflects elevation)

Quality control:

- ``n_records`` (int): number of 10-minute timestamps in the source file for that day; always 144 here (partial days are dropped)
- ``sensor_cleaning_records`` (int): number of records flagged ``sensor_cleaning`` (the operator cleaned the sensors in that interval)
- ``qc_comment`` (str): the distinct source comments of that day joined by "; ", e.g. "Tracking device not operational", "Power supply failure", "Sensors not cleaned"; NaN when the source has no comment

**Default task and leakage guard:** regression of ``ghi_kwh_m2_day``, the daily solar
energy reaching a horizontal surface, from the station's location, the calendar and the
day's weather (temperature range, humidity, wind, pressure). Nine columns are kept in
``frame`` but left out of ``X``:

- ``host_institution`` and ``date`` are identifiers (``year``, ``month``, ``day_of_year`` carry the calendar).
- ``qc_comment``, ``n_records`` and ``sensor_cleaning_records`` are QC metadata.
- ``ghi_rsi_kwh_m2_day`` measures the target itself with a second sensor.
- ``dni_kwh_m2_day`` and ``dhi_kwh_m2_day`` are the two components that make up GHI
  (GHI = DNI x cos(solar zenith) + DHI), so together they almost determine the target.
- ``ghi_max_wm2`` is the peak of the target's own 10-minute series.

As a sanity check (run for this snapshot), with the 6,993 rows that have a target,
training on days before 2016-05-01 (3,741 rows) and testing on the last full year,
2016-05-01 to 2017-04-30 (3,252 rows), with stations and provinces one-hot encoded plus a
sin/cos of ``day_of_year``: HistGradientBoostingRegressor reaches R^2 = 0.83 (MAE 0.52
kWh/m2) and LinearRegression R^2 = 0.78 (MAE 0.61; missing ``elevation_m`` dropped). Naive
baselines on the same test year: predicting the training mean gives MAE 1.51 (R^2 about
0); the station-by-month climatology of the training years gives R^2 = 0.67 (MAE 0.69,
on the 92% of test rows whose station-month occurs in training); yesterday's value
(persistence) gives R^2 = 0.68 (MAE 0.61). Weather explains the cloudy and dusty days
that the climatology misses. If you pick another target with ``target=...``, remove the
columns derived from it yourself: for ``target="dni_kwh_m2_day"`` drop ``ghi_kwh_m2_day``,
``ghi_rsi_kwh_m2_day``, ``dhi_kwh_m2_day`` and ``ghi_max_wm2`` from the features.

About 1.4% of rows (102) have a missing target. Drop them before fitting
(``df = df[df.ghi_kwh_m2_day.notna()]``); ``elevation_m`` is missing for every
Bahawalpur row, so use a model that handles NaN or drop that column.

**How it was built:** ``scripts/build_pak_solar_radiation.py`` takes these steps:

1. Read the dataset record from the ENERGYDATA.info CKAN API and check that its licence is
   still ``CC-BY-4.0``.
2. Download the nine ``_QC`` station CSVs and eight header XLSX files from ENERGYDATA.info
   (the raw ZIPs are not used). ENERGYDATA.info's file CDN showed a bot-check page to
   Python HTTP clients in December 2026; the script does not get around it but accepts the
   same files, downloaded by hand with a browser or ``curl``, via ``--cache-dir``.
3. Check every CSV's column list, and read coordinates, elevation, equipment tier, host
   institution, units and time zone (UTC+5) from the header files.
4. Set 10-minute values that are not real measurements to missing:

   - Bahawalpur, 2015-05-11 13:20 to 2015-05-13 15:40: 303 DNI/DHI records the source
     marks as "DNI/DHI data modeled after Erbs, Klein, Duffie (Solar Energy 28, 1982)".
   - Lahore: 13 barometric-pressure records of 599.9-600.0 hPa (Dec 2016 - Jan 2017),
     a sensor floor value at a 220 m station whose normal pressure is about 985 hPa. All
     of them fall on days that are already incomplete, so no daily value changes.

5. Group the records by station and calendar day and keep only days for which the source
   file has all 144 timestamps (this drops just the partial first and last day of each
   station).
6. Compute each daily value only if all 144 records of that variable are valid; otherwise
   the value is missing. Irradiance is integrated: sum(W/m2) x (10/60) h / 1000 = kWh/m2.
7. Round (irradiation to 4 decimals, means to 2), sort by station and date, and write the
   gzipped CSV.

No values are imputed, gap-filled or modelled. Dropped from the source: the 10-minute
resolution (about 1 million records would not fit the package size limit), wind direction
and its standard deviation (a daily mean of a circular quantity is not meaningful without
extra processing), and the raw logger ZIPs.

**Caveats and known biases:**

- **Measured, but only at nine points.** The values are ground measurements by
  calibrated sensors, not satellite-derived or reanalysis estimates. But nine stations
  cannot describe the whole country: the north (Gilgit-Baltistan, Azad Jammu and Kashmir,
  most of Khyber Pakhtunkhwa) and western Balochistan have no station.
- **Short and old.** Two and a half years at most, ending April 2017. From 2018 the
  stations were run by the Government of Pakistan with NREL and USAID; that later data is
  not part of this World Bank dataset.
- **Gaps are real gaps.** 102 station-days have no target, mostly power-supply failures
  in Bahawalpur (Feb-Jun 2016) and Lahore (Dec 2016 - Jan 2017). DNI and DHI are also
  missing on 301 days, mostly when the Tier 1 sun trackers at Bahawalpur and Islamabad
  were broken ("Tracking device not operational"); GHI is still measured then.
- **Quetta's sensors were not cleaned** from 2015-09-24 to 2015-12-29 (source comment
  "Sensors not cleaned", 97 days). Dust on the sensors can lower irradiance readings in
  that period. The values are kept as published; filter on ``qc_comment`` if you want to
  exclude them.
- **Daily aggregation uses the timestamps as published.** The header files do not say
  whether a timestamp marks the start or the end of its 10-minute interval. At midnight
  irradiance is zero, so the daily irradiation does not depend on it; daily temperature
  statistics can shift by at most one record.
- **Two kinds of station.** Tier 2 stations measure DNI and DHI with a Rotating
  Shadowband Irradiometer, which is less accurate than the Tier 1 tracker with
  pyrheliometer. The pyranometer GHI (the target) is a thermopile sensor at every station.
- **Bahawalpur metadata is incomplete**: no header file, coordinates from a report
  abstract, elevation missing.
- **Source oddity, kept as published:** one Hyderabad record has ``sensor_cleaning`` = 0.1
  instead of 0 or 1; it is counted as a cleaning record.

**Suggested tasks:**

1. Beginner regression: predict ``ghi_kwh_m2_day`` from weather and calendar features with
   LinearRegression and a gradient-boosting model; compare them with the station-by-month
   climatology and with yesterday's value (persistence).
2. Transfer across places: train on eight stations and test on the ninth with
   ``GroupKFold`` by ``station``. Which station is hardest to predict, and why (altitude,
   coast, dust)?
3. Time-series forecasting: forecast tomorrow's GHI per station from the previous days'
   GHI and weather, with a strict time-based split.
4. Sensor comparison: compare ``ghi_rsi_kwh_m2_day`` with ``ghi_kwh_m2_day`` at the seven
   Tier 2 stations and model the difference (bias vs. temperature, season, cleaning).
5. Energy planning: compute each station's mean annual irradiation (kWh/m2/year) and
   estimate the yearly output of a 1 kW rooftop PV system in each city.

**Citation / attribution:**

Data obtained from the World Bank via ENERGYDATA.info, under a project funded by the
Energy Sector Management Assistance Program (ESMAP). Pakistan - Solar Radiation
Measurement Data (World Bank Data Catalog dataset 0038550), measurements by CSP Services
GmbH with host institutions NED-UET Karachi, MUET Hyderabad, NUST Islamabad, BUET Khuzdar,
UET Lahore, MNS-UET Multan, UET Peshawar, BUITEMS Quetta and Quaid-e-Azam Solar Park
Bahawalpur: https://energydata.info/dataset/pakistan-solar-radiation-measurement-data.
Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes made by
pakdata: 10-minute quality-controlled data aggregated to daily totals and means, 303
modelled DNI/DHI records and 13 impossible pressure records set to missing, columns
renamed (snapshot 2026.12).
