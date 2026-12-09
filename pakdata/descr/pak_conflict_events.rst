.. _pak_conflict_events_dataset:

Pakistan organised-violence events, 1989-2025 (UCDP Georeferenced Event Dataset)
--------------------------------------------------------------------------------

The Uppsala Conflict Data Program (UCDP) at Uppsala University records every event of
organised violence that killed at least one person, worldwide, from news reports, NGO
and UN reports and other sources. UCDP counts three kinds: fighting between a
government and an armed group or another state (state-based), fighting between two
organised non-state groups (non-state), and attacks by a government or an organised
group on unarmed civilians (one-sided). This dataset is every event in UCDP's
Georeferenced Event Dataset (GED) 26.1 that took place in Pakistan and could be placed
in a province: one row per event, with its date, place, the two sides and UCDP's
estimate of how many people died.

Each row stands for people who were killed. The data is published so that violence can
be studied, counted and, ideally, reduced. Please use it with that in mind: report
deaths as estimates, avoid sensational framing, and do not use it to profile or
target ethnic, religious or regional groups. Most actors are governments and armed
organisations, but in non-state conflicts UCDP also labels informally organised ethnic,
sectarian or tribal groups (e.g. 'Mohajir', 'Shia (Pakistan)') and supporters of named
politicians. These labels refer to the armed groups that took part in specific clashes,
not to whole communities, and should not be read as blaming a community.

**Data Set Characteristics:**

:Number of Instances: 9,025 events (of 9,077 GED events located in Pakistan; 52 events coded only to "Pakistan" or "LoC" with no province were dropped, see Caveats)
:Number of Attributes: 13 features (5 categorical, 8 numeric) + target; the frame has 26 columns
:Default target: ``deaths_best`` (UCDP's best estimate of people killed in the event, all sides and civilians)
:Time coverage: 25 January 1989 to 31 December 2025 (event start dates); 94% of events are from 2007 onwards
:Geographic coverage: Pakistan, including Azad Jammu and Kashmir and Gilgit-Baltistan. Events by province: Khyber Pakhtunkhwa 6,315 (3,520 of them in the former FATA), Balochistan 1,680, Sindh 431, Azad Jammu and Kashmir 353, Punjab 216, Islamabad Capital Territory 17, Gilgit-Baltistan 13
:Source: Uppsala Conflict Data Program (UCDP), UCDP Georeferenced Event Dataset (GED) Global version 26.1, file ``GEDEvent_v26_1.csv`` in https://ucdp.uu.se/downloads/ged/ged261-csv.zip, listed on the UCDP Dataset Download Center https://ucdp.uu.se/downloads/ (codebook linked there). Rows with ``country_id == 770`` (Pakistan).
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. The UCDP download page states that all UCDP datasets are free of charge and licensed under CC BY 4.0, and may be used and redistributed provided the relevant publications are cited (see Citation). Attribution is required; there is no share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08; GED 26.1 file dated 2026-06-08)

**Columns:**

Identifiers, dates and names (kept in ``frame``, not in ``X``):

- ``event_id`` (int): UCDP's event id (``id`` in GED), unique per row
- ``date_start``, ``date_end`` (date): earliest and latest possible date of the event
- ``conflict_name`` (str): UCDP conflict name, e.g. "Pakistan: Government" or "TTP - Civilians"
- ``dyad_name`` (str): the two sides joined, e.g. "Government of Pakistan - TTP"
- ``adm_2_ucdp`` (str): UCDP's second-level unit, verbatim, e.g. "North Waziristan", "Khyber agency", "Peshawar district". 167 missing (event placed only to a province)

Features:

- ``year`` (int), ``month`` (int 1-12): year of the event (GED ``year``) and month of ``date_start``
- ``type_of_violence`` (category): "state-based", "non-state" or "one-sided"
- ``side_a`` (category, 41 levels): the government or group on side A (for one-sided violence, the perpetrator)
- ``side_b`` (category, 43 levels): the opponent; "Civilians" for one-sided violence
- ``province`` (category): official province name, mapped from UCDP's ``adm_1`` (see How it was built)
- ``adm_1_ucdp`` (category): UCDP's ``adm_1`` verbatim. It keeps "Federally Administered Tribal Areas" separate from "Khyber Pakhtunkwa province" (UCDP's spelling)
- ``latitude``, ``longitude`` (decimal degrees, WGS84): UCDP's event location, rounded to 4 decimals
- ``where_prec`` (int 1-5): location precision. 1 = exact place, 2 = within about 25 km, 3 = district (adm_2), 4 = province (adm_1), 5 = a larger area such as a border region. Coordinates of a precision 3-5 event are the centre of that area, not the place it happened
- ``date_prec`` (int 1-5): date precision. 1 = exact day, 2 = within 2-6 days, 3 = week, 4 = month, 5 = longer than a month (events of type 4-5 often sum several clashes)
- ``event_clarity`` (int): 1 = a clearly described single event, 2 = an aggregate of several incidents (117 rows)
- ``number_of_sources`` (int, nullable): number of source reports UCDP used. Missing for 4,302 events where UCDP did not record it (UCDP code -1, almost all events before 2013); a missing value is not zero

Fatalities (people; all excluded from ``X`` except the target):

- ``deaths_side_a``, ``deaths_side_b`` (people): deaths on each side
- ``deaths_civilians`` (people): civilians killed
- ``deaths_unknown`` (people): deaths of unknown status
- ``deaths_best`` (people, target): UCDP's best estimate; always equals the sum of the four columns above
- ``deaths_low``, ``deaths_high`` (people): UCDP's low and high estimates

**Default task and leakage guard:** regression of ``deaths_best``, the number of people
killed in an event, from when and where it happened, who fought, the type of violence
and how precisely UCDP could place and date it. Twelve columns stay in ``frame`` but out
of ``X``:

- ``event_id`` is an identifier; ``date_start`` and ``date_end`` are raw dates (``year`` and ``month`` carry the time).
- ``conflict_name`` and ``dyad_name`` just repeat ``side_a`` and ``side_b`` as text; ``adm_2_ucdp`` is a free-form name.
- ``deaths_side_a``, ``deaths_side_b``, ``deaths_civilians`` and ``deaths_unknown`` sum exactly to the target, and ``deaths_low`` and ``deaths_high`` bracket it.

The target is very skewed (median 2, mean 5.3, maximum 149, 1,228 events with 0 in
the best estimate), so model ``log1p(deaths_best)``. As a sanity check, a
HistGradientBoostingRegressor on ``log1p`` with categories as integer codes, in 5-fold
shuffled cross-validation, reaches MAE 3.65 deaths and R^2 0.38 on the log scale. The naive
baseline (always predict the median, 2) has MAE 4.33 and R^2 -0.08 on the log scale;
the median per ``type_of_violence`` does no better (MAE 4.28). Shuffled folds mix years,
so they are optimistic. Trained on 1989-2020 and tested on 2021-2025, the same model gets
MAE 2.44 against 2.73 for the training median, and log-scale R^2 only 0.01 (median
-0.30). Event death tolls are hard to predict, and that is an honest result to teach
with. If you choose another target with ``target=...``, drop the columns derived from it
yourself. For example, with ``target="deaths_civilians"`` drop the other fatality columns;
with ``target="type_of_violence"`` (3-class classification) drop ``side_b``, which is
"Civilians" exactly when the type is one-sided.

**How it was built:** ``scripts/build_pak_conflict_events.py`` takes these steps:

1. Read the UCDP download page and check that it still says the datasets are licensed
   under CC BY 4.0 and may be redistributed, and that GED 26.1 is still the version listed.
2. Download ``ged261-csv.zip`` (39 MB) from ucdp.uu.se, resuming if the connection
   drops, and check its size against the server's.
3. Read the 417,968-event global CSV in chunks, check the expected columns, and keep the
   9,077 events with ``country_id == 770`` (events located in Pakistan, whoever the sides are).
4. Map UCDP's ``adm_1`` to official province names and stop if any spelling is unknown:

   - "Khyber Pakhtunkwa province" and "Federally Administered Tribal Areas" -> Khyber Pakhtunkhwa (FATA merged into the province in 2018)
   - "Balochistan province" -> Balochistan; "Punjab province" -> Punjab; "Sindh province" -> Sindh
   - "Islamabad Capital territory" -> Islamabad Capital Territory
   - "Azad Jammu & Kashmir" -> Azad Jammu and Kashmir; "Gilgit-Baltistan" -> Gilgit-Baltistan

5. Drop the 52 events with no ``adm_1`` (located only to "Pakistan" or the Line of Control).
6. Drop the free-text news columns (``source_article``, ``source_headline``,
   ``source_original``, ``source_office``, ``source_date``) and ``where_description``,
   ``where_coordinates``, ``geom_wkt``, and the redundant or constant columns
   (``relid``, ``active_year``, ``code_status``, the numeric conflict/dyad/side ids,
   ``gwnoa``/``gwnob``, ``priogrid_gid``, ``country``, ``country_id``, ``region``).
7. Rename the columns, add ``month``, recode ``type_of_violence`` from 1/2/3 to names,
   turn UCDP's ``number_of_sources = -1`` ("not recorded") into a missing value, round the
   coordinates to 4 decimals, and sort by start date and event id.

No values are imputed, recomputed or added. The kept events add up to 48,264 deaths (best
estimate; low 46,983, high 57,594): 39,068 in state-based, 5,051 in one-sided and 4,145 in
non-state violence.

**Caveats and known biases:**

- **Estimates from reports, not a death register.** UCDP codes events from media and
  other reports and counts only deaths it can attribute to an organised actor. Many
  deaths are never reported or cannot be attributed, especially in the former FATA,
  where journalists had little access, so true totals are likely higher. Use
  ``deaths_low``/``deaths_high`` to show the uncertainty.
- **Dropped events.** The 52 events with no province carry 2,421 deaths, among them two
  year-long country-wide aggregates of Government of Pakistan - TTP fighting (1,428 deaths
  in 2009 and 728 in 2010) and India-Pakistan clashes on the Line of Control. Province or
  national totals from this dataset are therefore lower than UCDP's own Pakistan totals.
- **Locations can be approximate.** 2,099 events have ``where_prec`` 3-5, so their
  coordinates are the centre of a district, province or border area. Do not plot them as
  exact points.
- **Reporting changes over time.** Events before 2007 are few, partly because less was
  reported and coded. ``number_of_sources`` is missing for almost every event before 2013
  (UCDP did not record it then), so it acts as a proxy for the coding period.
- **Old units in the source.** UCDP's ``adm_1``/``adm_2`` follow pre-2018 boundaries
  (FATA agencies such as "Khyber agency"). ``province`` maps FATA to Khyber Pakhtunkhwa;
  ``adm_1_ucdp`` keeps the distinction.
- **Kashmir.** Events in Azad Jammu and Kashmir are mostly India-Pakistan exchanges of
  fire across the Line of Control. UCDP places them in Pakistan by location; this says
  nothing about the territory's legal status.
- **Source anomalies, kept as published.** In 61 events ``deaths_low`` is above
  ``deaths_best`` and in 141 events ``deaths_high`` is below it (202 events in all,
  mostly 2008-2010, differences of one or two deaths).
- **Missing values.** Only ``adm_2_ucdp`` (167) and ``number_of_sources`` (4,302) have
  missing values. Zero deaths are real values, not missing ones: all 1,228 events with
  ``deaths_best`` = 0 have ``deaths_high`` above 0, which keeps them in GED.
- **Imbalanced.** 84% of events are state-based, 70% are in Khyber Pakhtunkhwa, and the
  Government of Pakistan is side A in 73% of events.

**Suggested tasks:**

1. Regression with a skewed target: predict ``log1p(deaths_best)`` with
   HistGradientBoostingRegressor, compare it with the median baseline, then compare shuffled
   cross-validation with a train-on-past, test-on-recent split.
2. Classification: predict ``type_of_violence`` (``target="type_of_violence"``) from place,
   time and ``side_a`` after dropping ``side_b``; discuss the class imbalance.
3. Time series: count events or sum ``deaths_best`` per province and month, and forecast
   the next year. Note the 2009-2010 peak (6,086 and 6,523 deaths) and the rise again in 2023-2025 (3,301 in 2025).
4. Spatial analysis: map events with ``where_prec`` 1-2 and cluster them with DBSCAN on
   latitude and longitude; compare the clusters with ``adm_2_ucdp``.
5. Uncertainty: study the width ``deaths_high - deaths_low`` against ``where_prec``,
   ``date_prec`` and year.

**Citation / attribution:**

Davies, Shawn, Therese Pettersson and Magnus Oberg (2026). Organized violence 1989-2025,
and violent political protests. Journal of Peace Research.
https://doi.org/10.1093/jopres/xjag046

Sundberg, Ralph and Erik Melander (2013). Introducing the UCDP Georeferenced Event
Dataset. Journal of Peace Research 50(4).

Data: Uppsala Conflict Data Program (UCDP), UCDP Georeferenced Event Dataset (GED) Global
version 26.1, https://ucdp.uu.se/downloads/. UCDP is part of and funded by DEMSCORE,
national research infrastructure grant 2021-00162 from the Swedish Research Council.
Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes made by
pakdata: subset to events located in Pakistan with a province-level location, free-text
news columns and redundant ids dropped, columns renamed, admin-1 names mapped to
official province names (snapshot 2026.12).
