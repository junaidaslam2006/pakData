.. _pak_dengue_dataset:

Pakistan reported dengue cases: national, province and district counts, 1994-2025 (OpenDengue)
-----------------------------------------------------------------------------------------------

Dengue is a mosquito-borne viral disease that comes back to Pakistan every year after the
monsoon. The national yearly totals below rise from a few hundred cases a year in the
1990s to 78,802 in 2022, the largest on record here. The OpenDengue project at the London School of Hygiene & Tropical Medicine collects
publicly reported dengue case counts from government bulletins, WHO reports and published
papers into one open database. This dataset holds every Pakistan record in OpenDengue's
"highest temporal resolution" extract, release V1.3.1. Each row is one reported case count
for one area (the whole country, a province or a district) and one period (a year, a
month or a week).

The records come from different sources and do not form one regular grid. Two columns,
``spatial_resolution`` and ``temporal_resolution``, say which slice each row belongs to,
so you can filter to one consistent slice (for example, district-level weekly counts) before
modelling.

**Data Set Characteristics:**

:Number of Instances: 922 records: 149 national (23 yearly, 20 monthly, 106 weekly), 280 province-level (84 monthly, 196 weekly) and 493 district-level weekly records for 39 districts
:Number of Attributes: 8 features (5 categorical, 3 numeric) + target; the frame has 14 columns
:Default target: ``dengue_cases`` (reported dengue cases in the area and period, count)
:Time coverage: 1994-01 to 2025-01, with large gaps. National yearly totals cover 1994-2022 (no data for 1996 and 1998-2002). National weekly counts cover 2013, Jan-Jun 2014 plus scattered weeks of Aug-Nov 2014, and Jul-Nov 2017. National monthly counts cover Jun 2023-Jan 2025. Province counts are monthly for 2019 and weekly for scattered weeks of Jul 2020-Aug 2021. District counts are weekly for scattered weeks of Jun 2021-Apr 2022.
:Geographic coverage: Pakistan. Province rows cover Punjab, Sindh, Khyber Pakhtunkhwa (two rows per period: "KPK" and "TDS-KP", the tribal districts), Balochistan, Islamabad Capital Territory and Azad Jammu and Kashmir. District rows cover 14 districts of Sindh, 13 of Khyber Pakhtunkhwa, 10 of Balochistan and 2 of Gilgit-Baltistan; there are no district rows for Punjab, Islamabad Capital Territory or Azad Jammu and Kashmir.
:Source: OpenDengue project, release V1.3.1, "highest temporal resolution" global extract, https://github.com/OpenDengue/master-repo/raw/main/data/releases/V1.3.1/Temporal_extract_V1_3_1.zip, linked from https://opendengue.org/data.html, filtered to ``adm_0_name == "PAKISTAN"``. Per-record provenance: https://raw.githubusercontent.com/OpenDengue/master-repo/main/data/raw_data/sourcedata_V1.3.1.csv. Versioned archive: https://doi.org/10.6084/m9.figshare.24259573. OpenDengue took the Pakistan numbers from: Pakistan NIH IDSR weekly bulletins (https://www.nih.org.pk/idsr-weekly-bulletin), Pakistan FELTP weekly field epidemiology reports (via ReliefWeb), WHO EMRO Pakistan weekly epidemiological bulletins (https://www.emro.who.int/pak/information-resources/dews-epidemiological-bulletins.html), WHO EMRO annual outbreak reports, the WHO Global Dengue Dashboard (https://worldhealthorg.shinyapps.io/dengue_global/), and three papers: https://pmc.ncbi.nlm.nih.gov/articles/PMC6003098/, https://www.mdpi.com/2076-393X/12/8/913 and https://bmcpublichealth.biomedcentral.com/articles/10.1186/s12889-020-08846-8
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. The OpenDengue data page states "Content licensed under CC BY 4.0". Attribution: cite the OpenDengue paper and the Figshare version as shown under Citation, and say that pakdata changed the data (see "How it was built"). There is no share-alike obligation.
:Snapshot: 2026.12 (OpenDengue V1.3.1, retrieved 2026-12-08)

**Columns:**

Where and when:

- ``region`` (category): ``"Pakistan"`` for national rows, otherwise the official province or
  territory name. The mapping from the source spellings (``adm_1_name``) is:
  ``PUNJAB`` -> Punjab, ``SINDH`` -> Sindh, ``KPK`` / ``KHYBER PAKHTUNKHWA`` / ``TDS-KP``
  -> Khyber Pakhtunkhwa, ``BALUCH`` / ``BALOCHISTAN`` -> Balochistan, ``ICT`` -> Islamabad
  Capital Territory, ``GILGIT BALTISTAN`` -> Gilgit-Baltistan, ``AJK`` -> Azad Jammu and
  Kashmir. The column is called ``region`` rather than ``province`` because 149 rows are national.
- ``district`` (str): district name as spelled by the source (upper case, e.g. ``KARACHI EAST``,
  ``KILLAABDULLAH``). Missing (NaN) on the 429 national and province rows. It is an identifier, so it is not a feature.
- ``area_name_source`` (str): the area label exactly as in the source (``PAKISTAN``, ``KPK``,
  ``TDS-KP``, ``BALUCH``, ...). It separates the two Khyber Pakhtunkhwa province rows: ``KPK``
  is the settled districts and ``TDS-KP`` the tribal districts (former FATA). Not a feature.
- ``spatial_resolution`` (category): ``national``, ``province`` or ``district`` (OpenDengue's Admin0/1/2)
- ``temporal_resolution`` (category): ``year``, ``month`` or ``week``
- ``period_start_date``, ``period_end_date`` (date): first and last day of the reporting
  period, both inclusive. Weeks run Sunday to Saturday. These are raw dates, so they are not features.
- ``year`` (int): reporting year as given by OpenDengue (the year of ``period_start_date``)
- ``month`` (int, 1-12): month of ``period_start_date`` (derived by pakdata)
- ``period_days`` (days): length of the period, ``period_end_date - period_start_date + 1`` (derived by pakdata)

What was counted:

- ``case_definition`` (category): OpenDengue's standardised case definition: ``Total``
  (793 rows; all reported cases, the definition used by the MoH/NIH bulletins and the WHO dashboard),
  ``Confirmed`` (112 rows; laboratory-confirmed cases, from the WHO EMRO bulletins and one paper) or
  ``Suspected and confirmed`` (17 rows; national yearly totals from papers)
- ``source_type`` (category): who published the original number, taken from the record ID prefix:
  ``Pakistan MoH/NIH bulletin`` (773), ``WHO EMRO bulletin`` (106),
  ``WHO Global Dengue Dashboard`` (20) or ``Published paper`` (23)
- ``source_record_id`` (str): OpenDengue source ``UUID``. Look it up in ``sourcedata_V1.3.1.csv``
  for the original URL and the extraction steps. Not a feature.
- ``dengue_cases`` (count): reported dengue cases. This is the target. It has no missing values;
  zeros are as published (see Caveats).

**Default task and leakage guard:** regression of ``dengue_cases`` from the area, the
slice, the timing (``year``, ``month``, ``period_days``) and the case definition and source.
Five columns are kept in ``frame`` but left out of ``X``: ``district``,
``area_name_source`` and ``source_record_id`` are names or identifiers, and
``period_start_date`` and ``period_end_date`` are raw dates. No column is derived from the
target, so there is nothing else to remove.

As a sanity check, a RandomForestRegressor (300 trees, one-hot features, ``log1p`` target,
5-fold shuffled cross-validation) reaches R^2 = 0.71 on ``log1p(dengue_cases)``, with a
mean absolute error of about 346 cases. The naive baseline (predict the training mean of
``log1p(dengue_cases)`` for the row's spatial x temporal slice) reaches R^2 = 0.41 and an
MAE of about 511 cases. Predicting the overall mean gives R^2 = 0.00. Much of the signal is
simply "yearly national totals are big, district weeks are small", and shuffled folds
mix weeks of the same outbreak. For honest results, pick one slice and validate
forward in time (see Suggested tasks).

**How it was built:** ``scripts/build_pak_dengue.py`` takes these steps:

1. Fetch https://opendengue.org/data.html and refuse to build unless it still states "CC BY 4.0".
2. Download the V1.3.1 temporal extract ZIP (55 MB; the CSV inside is 500 MB) into a
   temporary directory, check its 16 column headers, stream the CSV in chunks, and keep the
   922 rows with ``adm_0_name == "PAKISTAN"``. The download is then deleted.
3. Download ``sourcedata_V1.3.1.csv`` and check that every Pakistan record ID has a source entry.
4. Map the province spellings to the official names (mapping above; an unknown spelling stops
   the build). Map Admin0/1/2 and Year/Month/Week to readable labels.
5. Drop the constant or empty code columns (``adm_0_name``, ``full_name``, ``ISO_A0``,
   ``FAO_GAUL_code``, ``RNE_iso_code``, ``IBGE_code``), rename the rest, and derive ``month``,
   ``period_days`` and ``source_type``.
6. Check that the counts are whole numbers, that every period ends on or after its start
   and that no record is duplicated, then sort by resolution, region, area, district and date.

No values are imputed, recomputed or added; every ``dengue_cases`` value is as published
by OpenDengue V1.3.1.

**Caveats and known biases:**

- **Reported cases, not infections.** Most dengue infections are mild or have no symptoms and
  are never reported. Reporting effort, laboratory capacity and case definitions changed over
  time and differ between provinces.
- **Overlapping slices: do not add everything up.** The same cases can appear in several rows:
  a national year and the weeks of that year (2013, 2017), a province and its districts (Sindh
  in Aug 2021), and national rows from different sources. The sum over all rows
  (505,022) is meaningless. Filter to one slice first.
- **Sources disagree.** The 2019 province monthly counts (MoH, ``Total``) add up to 24,518,
  while the national 2019 total from a published paper is 48,330. The 2017 WHO EMRO weekly
  confirmed counts sum to 24,685, against 25,023 suspected and confirmed for the year.
- **The national yearly series mixes case definitions.** The national yearly totals for
  2006-2010 and 2016 are laboratory-confirmed only (``case_definition == "Confirmed"``, from
  the BMC Public Health paper). The other 17 years are suspected and confirmed. The two are
  not comparable, so plotting all 23 years as one series shows artificial drops (for
  example, the PMC6003098 paper gives about 3,000 cases for 2006 and 10,416 for 2010, against
  1,931 and 9,785 confirmed here). Filter on ``case_definition`` first.
- **The 2003 national total (17) is probably a death count.** OpenDengue lists 17 cases for
  2003, citing Table 2 of https://pmc.ncbi.nlm.nih.gov/articles/PMC6003098/. In that table
  the 2003 row gives 1000 cases and 17 deaths, so 17 appears to be the deaths column. The
  value is kept as OpenDengue publishes it; treat 2003 as unreliable. The smallest
  well-sourced yearly total is 25 (2004).
- **Zeros may mean "not reported".** 69% of province weekly rows and 65% of district weekly
  rows are 0. Some are true zeros in the dry season, but others look like reporting gaps.
  Over the same 28 bulletin weeks of 2020-2021, ``KPK`` reports 0 in every week and
  Punjab 6 cases in total, while Sindh reports 2,608 and Balochistan 1,200. In the 2019
  monthly data, Punjab (8,799) and KPK (5,214) were the two largest. OpenDengue publishes
  these zeros, so they are kept. Treat them with care.
- **Digitised and derived values.** Some national figures were read off charts by OpenDengue
  (the 2013 WHO EMRO weekly curve, and the yearly totals from the 2024 Vaccines paper), and some
  weekly values are differences between cumulative totals. Expect small reading errors. The 2013
  weekly series repeats the value 39 for many weeks, which looks like a digitising artefact.
- **Patchy coverage.** Weeks are missing between bulletins (the weekly rows are not
  contiguous), and there are no province or district rows for 2022 onwards. District rows cover
  only 39 districts in four provinces; Punjab, the most populous
  province, has none. Gilgit-Baltistan has only two district-week rows, for Hunza and Nagar.
- **Old names and spellings.** District names are the bulletins' spellings (``KILLAABDULLAH``,
  ``LAKKI MARAWAT``, ``KARACHI MALIR``) and are not matched to ``pak_census_districts``.

**Suggested tasks:**

1. Seasonality: take the national monthly series (Jun 2023-Jan 2025) or the 2013 and 2017
   national weekly series, plot cases against ``month``, and find the post-monsoon peak
   (September-November).
2. Forecasting: on the district weekly slice, predict next week's cases from the last few
   weeks of the same district. Validate forward in time and compare with a persistence
   baseline ("same as last week").
3. Climate and health: join the province or national monthly counts with ``pak_weather``
   (rainfall and temperature, aggregated to province-month) and test whether rainfall one or
   two months earlier predicts dengue.
4. Data quality: compare the 2019 province monthly totals with the national total from
   the papers, and list the weeks where a province reports 0. Discuss what the zeros mean.
5. Count regression: fit a Poisson or Tweedie model (``HistGradientBoostingRegressor(loss="poisson")``)
   on one slice and compare it with squared-error regression on ``log1p(dengue_cases)``.

**Citation / attribution:**

Clarke J, Lim A, Gupte P, Pigott DM, van Panhuis WG, Brady OJ. A global dataset of
publicly available dengue case count data. Sci Data. 2024 Mar 14;11(1):296.
https://doi.org/10.1038/s41597-024-03120-7

Clarke J, Lim A, Gupte P, Pigott DM, van Panhuis WG, Brady OJ. OpenDengue: data from the
OpenDengue database. Version [1.3.1]. figshare; 2026.
https://doi.org/10.6084/m9.figshare.24259573

(c) the OpenDengue project, The Dengue Mapping and Modelling Group, LSHTM, London UK.
Content licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/),
https://opendengue.org/data.html. The original sources of the Pakistan records are listed
under Source above. Changes made by pakdata: Pakistan rows only, province names
harmonised, columns renamed, constant code columns dropped, and ``month``,
``period_days`` and ``source_type`` derived (snapshot 2026.12).
