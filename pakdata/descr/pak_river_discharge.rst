.. _pak_river_discharge_dataset:

Indus river system daily discharge (MODELLED, GloFAS v4) at 12 barrages, dams and gauges
------------------------------------------------------------------------------------------

The Indus and its tributaries (Kabul, Jhelum, Chenab and the Panjnad) carry Pakistan's
water from the Himalaya and Karakoram to the Arabian Sea. They are low in winter, rise with
snow and glacier melt in spring, and peak with the monsoon in July and August. This dataset
gives the daily flow in cubic metres per second at 12 well-known points on the system, from
Besham Qila above Tarbela down to Kotri, for 1 January 1997 to 30 November 2026.

The numbers are **MODELLED, not measured**. They come from the Global Flood Awareness System
(GloFAS v4), a global hydrological model run by the Copernicus Emergency Management Service.
They are not WAPDA or IRSA gauge readings. The model knows the big reservoirs but not the
canal withdrawals, so it gets the shape of floods and seasons right and overstates the flow
on the lower Indus (see Caveats).

**Data Set Characteristics:**

:Number of Instances: 131,112 site-days (12 sites x 10,926 days)
:Number of Attributes: 11 features (4 categorical, 7 numeric) + target; the frame has 14 columns
:Default target: ``river_discharge_m3s`` (modelled mean daily river discharge, m3/s)
:Time coverage: 1997-01-01 to 2026-11-30, daily. GloFAS v4 reanalysis to 2022-07-31, consolidated values 2022-08-01 to 2023-05-31, forecast-based values from 2023-06-01 (column ``source_period``)
:Geographic coverage: 12 GloFAS 0.05 degree grid cells on the Indus system in Pakistan: Khyber Pakhtunkhwa (Besham Qila, Tarbela, Nowshera), Punjab (Kalabagh, Chashma, Taunsa, Marala, Panjnad), Sindh (Guddu, Sukkur, Kotri) and Azad Jammu and Kashmir (Mangla)
:Source: Copernicus Emergency Management Service (CEMS), Global Flood Awareness System (GloFAS) v4 river discharge, served by the Open-Meteo Flood API, https://flood-api.open-meteo.com/v1/flood (documentation: https://open-meteo.com/en/docs/flood-api). Models ``seamless_v4`` (stored values), ``consolidated_v4`` and ``forecast_v4`` (used to label ``source_period``).
:License: GloFAS data: CEMS-FLOODS datasets licence, https://ewds.climate.copernicus.eu/licences/cems-floods. It allows free reproduction, distribution, communication to the public, adaptation and combination with other data. Anyone who redistributes the data must give the source notice "Contains modified Copernicus Emergency Management Service information [year]". Open-Meteo's API output is CC BY 4.0, https://open-meteo.com/en/licence (https://creativecommons.org/licenses/by/4.0/), and requires attribution. There is no share-alike obligation. The CEMS-FLOODS licence states that the data is information only and is not a flood warning: official flood warnings in Pakistan come only from PMD, the Federal Flood Commission (FFC) and NDMA/PDMAs.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Identifiers and static attributes:

- ``date`` (date): the day (UTC). A raw date, so not a feature; use ``year``, ``month`` and ``day_of_year``.
- ``site`` (category): the barrage, dam or town the grid cell stands for
- ``river`` (category): Indus, Kabul, Jhelum, Chenab or Panjnad
- ``province`` (category): province or territory of the named barrage or dam (official names). Mangla Dam is in Mirpur District, Azad Jammu and Kashmir. The cell chosen for Mangla lies in the reservoir just above the dam.
- ``latitude``, ``longitude`` (degrees): centre of the GloFAS grid cell used. It can be up to about 0.1 degree from the structure itself (see "How it was built").

Calendar and data origin:

- ``year``, ``month``, ``day_of_year`` (integers): taken from ``date``
- ``source_period`` (category): ``reanalysis`` (to 2022-07-31: GloFAS v4 reanalysis driven by ERA5 weather), ``consolidated`` (2022-08-01 to 2023-05-31: GloFAS v4 consolidated runs after the reanalysis ends) or ``forecast`` (from 2023-06-01: values from GloFAS operational forecast runs, as served by Open-Meteo's seamless series)

Flow:

- ``river_discharge_lag7_m3s`` (m3/s): ``river_discharge_m3s`` of the same site 7 days earlier. NaN for the first 7 days of 1997.
- ``river_discharge_lag14_m3s`` (m3/s): the same, 14 days earlier. NaN for the first 14 days of 1997.
- ``river_discharge_m3s`` (m3/s): modelled mean daily discharge, rounded to 0.01. Default target.
- ``high_flow_p95`` (0/1): 1 if ``river_discharge_m3s`` is above the site's 95th percentile over its 1997-2022 reanalysis days. It is about 5% of days by construction. It is made from the target, so it is not a feature.

The 95th percentiles are, in m3/s: Besham Qila 7,193, Tarbela 6,727, Nowshera 1,399,
Kalabagh 8,491, Chashma 8,629, Taunsa 8,767, Guddu 11,966, Sukkur 11,911, Kotri 11,772,
Mangla 1,341, Marala 1,293 and Panjnad 3,490.

The only missing values are the 84 lag-7 and 168 lag-14 cells at the very start of the
series. The target has no missing values.

**Default task and leakage guard:** a 7-day-ahead forecast. The task is to predict today's
``river_discharge_m3s`` from the site, the season and the flow 7 and 14 days earlier. Two
columns are kept in ``frame`` but left out of ``X``:

- ``date`` is a raw date.
- ``high_flow_p95`` is the target thresholded, so it leaks the target.

No lag shorter than 7 days is included, so the features describe only what was known a
week earlier. As a sanity check, HistGradientBoostingRegressor was trained on 1997-2015 and
tested on 2016-2021. It reached R^2 = 0.925 (MAE 318 m3/s). Two naive baselines:

- persistence, i.e. predict ``river_discharge_lag7_m3s``: R^2 = 0.901 (MAE 399 m3/s)
- the site's day-of-year mean over 1997-2015: R^2 = 0.918 (MAE 404 m3/s)

The same model scores R^2 = 0.904 on the forecast-era rows (2023-06 to 2026-11). Strong
seasonality makes the task look easy, so judge models against these baselines and by MAE,
not by R^2 alone.

If you pick another target with ``target=...``, remove the columns derived from it yourself.
With ``target="high_flow_p95"``, drop ``river_discharge_m3s``. For a next-day forecast, build
your own 1-day lag with ``groupby("site")["river_discharge_m3s"].shift(1)``.

**How it was built:** ``scripts/build_pak_river_discharge.py`` takes these steps:

1. Fetch the CEMS-FLOODS licence page and the Open-Meteo licence page and check that the licence text is still there.
2. Snap each site to the river. GloFAS cells next to a big river can drain tiny side
   catchments: one cell beside the Tarbela cell carries 0.2 m3/s, where the chosen cell
   carries about 2,500 m3/s. So, for each site, the 0.05 degree cells within 0.1 degree of
   the structure were scanned (0.2 degree for Marala), and the cell with the largest
   mean 2010 discharge was kept. On every build the script checks the chosen cell
   against its 3x3 neighbours and stops if it carries less than 97% of the largest mean.
   At 2026-12-08 every chosen cell was the largest or within 1% of it. Besham Qila was
   the closest call, at 2,361 against 2,378 m3/s.
3. For each site, download the ``seamless_v4``, ``consolidated_v4`` and ``forecast_v4`` daily
   series. Open-Meteo returns no GloFAS v4 values before 1997-01-01 at these cells, although
   its documentation says the record starts in 1984.
4. Check where each value comes from. Up to 2023-05-31 every seamless value equals the
   consolidated value. From 2023-06-01 on, 99.9% of days equal the forecast product, and the
   rest equal the consolidated product. Label ``source_period`` by date, using the
   reanalysis end of July 2022 that Open-Meteo documents.
5. Add the calendar columns, the 7- and 14-day lags within each site, and ``high_flow_p95``.
   Round the discharge to 0.01 m3/s. Sort by site (upstream first) and then by date.
   Nothing is imputed: discharge values are exactly as served.
6. Check the result against known magnitudes and write the gzipped CSV.

Plausibility, measured against real gauges:

- **Tarbela:** the GloFAS mean over the reanalysis days (1997 to July 2022) is 1,910 m3/s,
  and over all 1997-2022 rows it is 1,916 m3/s. Gauged long-term inflow is about
  2,300-2,400 m3/s, so the model runs roughly 20% low here.
- **Lower Indus, 2010 flood peaks:** GloFAS gives 30,199 m3/s at Guddu, 30,548 m3/s at
  Sukkur and 29,647 m3/s at Kotri. Reported gauge peaks were about 1.1-1.15 million cusecs
  at Guddu and Sukkur (about 32,000 m3/s) and about 0.96 million cusecs at Kotri (about
  27,000 m3/s).
- **Tarbela, 2010 flood peak:** GloFAS gives 15,135 m3/s, well below the gauged inflow peak
  of about 0.8 million cusecs (about 23,000 m3/s).

**Caveats and known biases:**

- **MODELLED, not gauged.** These numbers are output from the GloFAS hydrological model (LISFLOOD),
  driven by ERA5 reanalysis weather. They are not WAPDA, IRSA or Federal Flood Commission
  measurements. Do not present them as observed flows.
- **No canal withdrawals.** Pakistan's barrages divert most of the river into canals,
  but the model does not. Its lower-Indus flows (Guddu, Sukkur, Kotri: means of about
  3,800-4,000 m3/s) are therefore far above what actually passes Kotri, where real flow is
  often near zero outside the monsoon. Treat the model's flows below the barrages as
  "natural" flows, not what reaches the sea.
- **Odd timing on the lower Indus.** In 2010 the modelled Kotri peak (2 August) arrives only
  a day after Sukkur's. The real flood wave took weeks to reach Kotri. In 2022 the Kotri
  cell peaks at 28,313 m3/s on 28 August, about twice the modelled Sukkur peak. That most
  likely reflects local Sindh rainfall routed into the river cell, not the main flood wave.
- **Zero-flow days.** 99 site-days are below 1 m3/s, 28 of them exactly 0. They are at
  Guddu, Sukkur, Kotri and Panjnad in some early Junes of 2000-2004 and in June 2022. They come from modelled
  reservoir filling in dry years. They are kept as published.
- **Upstream underestimates.** Tarbela's mean is about 20% low, and its 2010 peak is well
  below the gauge. Marala's mean (about 460 m3/s) is also well below the Chenab's gauged
  mean of roughly 1,000 m3/s. The Mangla cell lies in the reservoir and includes modelled
  reservoir effects.
- **Three products in one series.** The values come from the reanalysis (to July 2022), the
  consolidated runs (Aug 2022 to May 2023) and forecast-based runs (from June 2023). June to
  September means at Tarbela in 2023-2026 (4,293-4,911 m3/s) lie inside the 1997-2022 range
  (3,318-5,855 m3/s), so there is no obvious level shift. This has not been formally tested:
  use ``source_period`` to check or to exclude rows. Values for the last few months may still
  change when GloFAS reruns them.
- **Snapshot of a live service.** Open-Meteo may update the GloFAS archive, so a rebuild can
  differ slightly. The first 1997 rows have no lag values.
- **Information only, not a flood warning.** As the CEMS-FLOODS licence says, these values
  are not flood warnings. Official flood warnings in Pakistan come only from the Pakistan
  Meteorological Department (PMD), the Federal Flood Commission (FFC) and NDMA/PDMAs. The
  "7-day-ahead forecast" task is a machine-learning exercise, not an operational forecast.
- **Not independent sites.** The sites lie on one river network: Tarbela feeds Kalabagh,
  which feeds Chashma, and so on. Random row-wise splits leak across both days and sites, so
  split by time.

**Suggested tasks:**

1. Seven-day-ahead forecasting: beat the persistence (``river_discharge_lag7_m3s``) and
   day-of-year climatology baselines with gradient boosting. Train on 1997-2015, validate on
   2016-2021 and test on the forecast era.
2. Flood-day classification: predict ``high_flow_p95`` from the lags, season and site (drop
   ``river_discharge_m3s``). Check recall in July-August 2010 and 2022.
3. Routing: predict Sukkur's flow from upstream sites (Tarbela, Kalabagh, Taunsa, Nowshera,
   Mangla, Marala) a few days earlier. Pivot the frame wide by ``site`` first. Find the lag
   that works best.
4. Seasonality and trend: decompose each site's series and compare the timing of the
   snow-melt and monsoon peaks across the Kabul, Jhelum, Chenab and upper Indus.
5. Join with ``pak_weather`` on date to relate rainfall in the catchment cities to flow
   peaks.

**Citation / attribution:**

Contains modified Copernicus Emergency Management Service information [2026]. Global Flood
Awareness System (GloFAS) v4 river discharge (reanalysis to July 2022, then consolidated and
forecast-based values), Copernicus Emergency Management Service, licensed under the
CEMS-FLOODS datasets licence (https://ewds.climate.copernicus.eu/licences/cems-floods).
Retrieved via the Open-Meteo Flood API (https://open-meteo.com/en/docs/flood-api):
Zippenfenig, P. (2023). Open-Meteo.com Weather API [Computer software]. Zenodo.
https://doi.org/10.5281/ZENODO.7970649, licensed CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Changes made by pakdata: 12 grid cells
selected, series from three GloFAS products joined, lagged values and a high-flow flag
added, values rounded (snapshot 2026.12). Neither the European Commission, ECMWF nor
Open-Meteo is responsible for any use of this data.
