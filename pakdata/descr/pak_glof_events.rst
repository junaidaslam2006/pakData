.. _pak_glof_events_dataset:

Pakistan glacial lake outburst floods (GLOFs), 1661-2025
---------------------------------------------------------

A glacial lake outburst flood (GLOF) happens when water held back by a glacier, a
moraine or a landslide breaks out suddenly and rushes down the valley. In northern
Pakistan the classic case is a surging glacier that blocks a river (Khurdopin in the
Shimshal valley, Shisper above Hassanabad), fills a lake and then drains through a
tunnel under the ice. HMAGLOFDB is a peer-reviewed, version-controlled inventory of
every GLOF its authors could document in High Mountain Asia, from historical
travellers' accounts, scientific papers, satellite images and news reports. This
dataset is its Pakistan part: one row per documented outburst event.

**Data Set Characteristics:**

:Number of Instances: 151 GLOF events (every HMAGLOFDB v1.3.0 row with Country = "Pakistan")
:Number of Attributes: 30 features (6 categorical, 3 boolean, 21 numeric) + target; the frame has 45 columns
:Default target: ``lake_type`` (7 classes: type of the lake that drained, e.g. "Ice dammed", "Moraine dammed", "Supraglacial")
:Time coverage: 1661-2025 (22 events before 1900, 79 in 1900-1999, 48 since 2000; 2 events have no exact year). HMAGLOFDB says the database is quality controlled up to 31 Dec 2025.
:Geographic coverage: Pakistan: Gilgit-Baltistan (140 events) and Khyber Pakhtunkhwa (11, all in or near Chitral). No events are recorded elsewhere in Pakistan; the Hunza basin alone has 79.
:Source: Steiner, J. and Shrestha, F., HMAGLOFDB v1.3.0, Zenodo, 15 January 2026, https://doi.org/10.5281/zenodo.18257243 (file ``fidelsteiner/HMAGLOFDB-v1.3.0.zip``, table ``Database/GLOFs/HMAGLOFDB.csv``; all versions: https://doi.org/10.5281/zenodo.7271187; GitHub: https://github.com/fidelsteiner/HMAGLOFDB/tree/v1.3.0). Paper: Shrestha et al. (2023), Earth System Science Data 15, 3941, https://doi.org/10.5194/essd-15-3941-2023. The authors' file ``HMAGLOFDB_removed.csv`` (events dropped for lack of evidence) is not used.
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/, as stated in the HMAGLOFDB README and ``HMAGLOFDB_Metadata.yml``. The Zenodo record and the repository ``LICENSE`` file say CC0 1.0 (public domain). pakdata follows the stricter CC BY 4.0: credit the authors as in the citation below. There is no share-alike obligation.
:Snapshot: 2026.12 (HMAGLOFDB v1.3.0, retrieved 2026-12-08)

**Columns:**

Identifiers, names and dates (kept in ``frame``, not features):

- ``gf_id`` (int): HMAGLOFDB event id (unique across High Mountain Asia)
- ``year_approx`` (str): the source's approximate year, which differs from ``year`` only for "May to August 2003" (GF 404) and "2002-2004" (GF 522)
- ``date`` (datetime): event date, only where year, month and day are all known (45 events); otherwise missing. If a GLOF lasted several days, the source gives the last day.
- ``lake_name``, ``glacier_name`` (str): local names; "Unnamed" and "Unknown" kept as in the source
- ``lake_id`` (str): lake id in the ICIMOD lake inventory, or "Ephemeral", "Not mapped", "No lake"
- ``glacier_id`` (str): GLIMS glacier id of the glacier upstream of the lake

Time and place (features):

- ``year``, ``month``, ``day`` (numbers; month 89 and day 106 missing)
- ``province`` (category): "Gilgit-Baltistan" or "Khyber Pakhtunkhwa" (official pakdata names)
- ``river_basin`` (category): highest-order basin the flood drained into (Hunza, Gilgit, Bagrot, Chitral, Indus, ...)
- ``region_rgi`` (category): Randolph Glacier Inventory region code (14_1 Hindu Kush, 14_2 Karakoram, 14_3 western Himalaya)
- ``region_himap`` (category): HiMAP region number
- ``lake_lat``, ``lake_lon`` (degrees, WGS 84), ``lake_elevation_m`` (m a.s.l.): source lake location
- ``impact_lat``, ``impact_lon`` (degrees), ``impact_elevation_m`` (m a.s.l.): furthest observed impact downstream (71 missing)
- ``impact_type`` (category): how that impact was recorded ("Observation" or "Deposit")
- ``transboundary`` (bool): the lake drains into another country somewhere downstream (11 events)
- ``repeat_event`` (bool): the same lake also drained in another event (124 events)
- ``driver_glof`` (category): trigger of the outburst ("Intense rainfall", "High temperatures", ...; 131 "Unknown")

Lake and flood size (features, very sparse):

- ``lake_area_m2`` (m2): lake area before drainage (12 events)
- ``flood_volume_m3`` (m3): released volume (9 events)
- ``peak_discharge_m3s`` (m3/s): water discharge (3 events)

Impacts (features, very sparse; missing means "not reported", not zero):

- ``lives_lost`` (people, 5 events), ``people_displaced`` (2), ``livestock_killed`` (1)
- ``houses_destroyed`` (13), ``commercial_buildings_destroyed`` (4), ``houses_damaged`` (3)
- ``agricultural_land_lost_m2`` (m2, 2), ``hydropower_destroyed_mw`` (MW of installed capacity, 1), ``economic_damage_usd`` (USD, 2)
- ``damage_reported`` (bool, added by pakdata): True when any impact field in the source is filled, including the source's "+" (meaning "impact > 0 but no number") and text notes (67 events)

Process and free text (kept in ``frame``, not features):

- ``lake_type`` (category): the default target. "Ice dammed" 76, "Supraglacial" 29, "Unknown" 20, "Moraine dammed" 17, "Water pocket" 5, "Landslide dammed" 3, "Thermokarst" 1
- ``driver_lake`` (category): what formed the lake ("Surging glacier", "Glacier advance", ...)
- ``mechanism`` (category): how it drained ("Subglacial tunnel", "Supraglacial lake drainage", "Moraine collapse", ...)
- ``impact_description``, ``infrastructure_damage``, ``remarks`` (str): source notes
- ``ref_scientific``, ``ref_other`` (str): short scientific reference and other sources (links, "reporting by local villagers")

**Default task and leakage guard:** classify ``lake_type`` from where and when the event
happened (coordinates, elevation, basin, region, year, month), whether the lake drains
repeatedly, the trigger and the recorded impacts. Fourteen columns are kept in ``frame``
but left out of ``X``:

- ``gf_id``, ``lake_name``, ``glacier_name``, ``glacier_id`` and ``lake_id`` are identifiers.
  ``lake_id`` also gives the answer away ("Ephemeral" almost always means an ice-dammed lake).
- ``year_approx`` and ``date`` repeat ``year``/``month``/``day``.
- ``driver_lake`` and ``mechanism`` are recorded together with the lake type and nearly
  determine it ("Surging glacier" and "Subglacial tunnel" mean ice dammed,
  "Supraglacial lake drainage" means supraglacial).
- The five free-text and reference columns.

The same lake often drains again and again (151 events from about 52 distinct lake
locations; Khurdopin alone has 37), so a random split puts the same lake in train and
test. Sanity check, run on this snapshot (RandomForestClassifier, 500 trees, one-hot
categories, median imputation for missing numbers):

- stratified 5-fold, random: accuracy 0.89; the majority-class baseline ("Ice dammed") reaches 0.50.
- ``GroupKFold(5)`` grouped by lake location (``lake_lat``/``lake_lon`` rounded to 0.01 degrees):
  accuracy 0.57 against 0.47 for the majority class; balanced accuracy 0.54.

The honest number is the grouped one: the model mostly memorises known lakes.
"Unknown" is kept as a class because that is what the source says; drop those 20 rows if
you want a cleaner task. If you choose another target with ``target=...``, remove the
columns derived from it yourself. For example, with ``target="damage_reported"`` drop
every impact column, and with ``target="lives_lost"`` drop ``damage_reported``.

**How it was built:** ``scripts/build_pak_glof_events.py`` takes these steps:

1. Read the Zenodo record of HMAGLOFDB v1.3.0 (record 18257243) and check its version
   and licence.
2. Download the release zip from Zenodo and check its MD5 against the record.
3. Check that the release README still states CC BY 4.0, then read
   ``Database/GLOFs/HMAGLOFDB.csv`` (Windows-1252 encoded, 768 events) and check every
   column header. ``HMAGLOFDB_removed.csv`` is never read.
4. Keep the 151 rows with Country "Pakistan". Strip spaces and non-breaking spaces;
   "NA" and blank cells become missing.
5. Map provinces: "Gilgit - Baltistan" to "Gilgit-Baltistan"; "Khyber Pakhtunkhwa" and
   "Chitral" (one row, GF 443, which names the district) to "Khyber Pakhtunkhwa".
6. Parse numbers. Text in number columns becomes missing: "+" in ``houses_destroyed``
   (20), ``commercial_buildings_destroyed`` (1) and ``agricultural_land_lost_m2`` (17),
   and one note ("Damage at Hassanabad and Aliabad villages", GF 37, 1894). ``damage_reported``
   records that something was reported. "Y"/"N" becomes True/False.
7. Assemble ``date`` where year, month and day are all known, rename the columns and
   sort by ``gf_id``.
8. Drop 16 source columns: ``Country`` (constant), 12 columns that are empty for every
   Pakistan row (solid discharge, injured, sex- and disability-split counts,
   commercial damaged), ``LakeDB_ID`` (lake-inventory numbers), ``Sat_evidence`` (one
   Landsat scene pair) and ``Ref_scientific_full`` (long reference strings; the short
   form is kept in ``ref_scientific``). ``Lives_female`` has one value (1 of the 3 deaths
   in GF 471, Bindo Gol 2015) and is also dropped.

No value is imputed, recomputed or invented.

**Caveats and known biases:**

- **A record of documented events, not of all events.** Remote, unpopulated valleys and
  the centuries before satellites are under-recorded. Events cluster in the Hunza and
  Shimshal valleys because these were visited and studied, and a few lakes (Khurdopin,
  Karambar, Shisper) account for many rows. Absence of events in a valley is not
  evidence of safety.
- **Mixed evidence quality.** Pre-1900 events come from travellers and colonial reports;
  recent ones from satellite images and news. 38 Pakistan events cite only
  the HMAGLOFDB authors themselves ("This study") as the scientific source.
- **Impact figures are sparse and partial.** Only 5 events have a death toll (11 deaths
  in total) and 2 have an economic damage figure. A missing value means "not
  reported", not zero. ``hydropower_destroyed_mw`` is the installed capacity of the
  damaged plant (108 MW Golen Gol, Rogheli 2019), not lost output.
- **Sizes are estimates.** Lake area, volume and discharge are estimated from imagery
  or reports; see the ESSD paper for their uncertainties.
- **Dates.** 89 events have no month and 106 no day. GF 518 has no year at all and
  GF 522 only "2002-2004".
- **Source anomalies, kept as published:** GF 518 (Upper Indus) is labelled
  Gilgit-Baltistan, but its lake coordinates (35.83 N, 72.12 E) lie on the Swat/Dir side
  of the Hindu Kush and its ``glacier_id`` points about 100 km east of the lake; GF 734
  nearby is labelled Khyber Pakhtunkhwa. GF 734 has no river basin. GF 758 has no lake
  name. The newer GitHub version (commit 18d9d33, November 2026) changes the month of
  GF 732 (Dih, 2024) from 8 to 6; this snapshot keeps the v1.3.0 value.
- **Small and imbalanced.** 151 rows, 7 classes, 4 of them with 5 or fewer events.
  Use stratified or grouped cross-validation and report balanced accuracy.

**Suggested tasks:**

1. Beginner classification: predict ``lake_type`` with a decision tree and a random
   forest; compare random and lake-grouped cross-validation and explain the gap.
2. Binary classification: drop the "Unknown" rows and separate ice-dammed lakes from
   all others using elevation, coordinates, basin and month.
3. Impact classification: predict ``damage_reported`` (drop every impact column from the
   features) and discuss whether reporting bias, not hazard, drives the labels.
4. Time series / counting: count events per decade and per basin, and discuss how much
   of the trend reflects better observation rather than more floods.
5. Mapping: plot ``lake_*`` and ``impact_*`` coordinates and measure how far floods
   travelled (runout distance and elevation drop) where both are known.

**Citation / attribution:**

Steiner, J. and Shrestha, F. (2026): fidelsteiner/HMAGLOFDB: HMAGLOFDB v1.3.0 -
Database of GLOFs in High Mountain Asia. Zenodo. https://doi.org/10.5281/zenodo.18257243
(all versions: https://doi.org/10.5281/zenodo.7271187).

Shrestha, F., Steiner, J. F., Shrestha, R., Dhungel, Y., Joshi, S. P., Inglis, S.,
Ashraf, A., Wali, S., Walizada, K. M., and Zhang, T. (2023): A comprehensive and
version-controlled database of glacial lake outburst floods in High Mountain Asia,
Earth System Science Data 15, 3941, https://doi.org/10.5194/essd-15-3941-2023.

Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes made by
pakdata: Pakistan rows only, columns renamed and partly dropped, province spellings
standardised, "+" entries set to missing with a ``damage_reported`` flag, ``date``
assembled (snapshot 2026.12). Individual events cite their own original sources in
``ref_scientific`` and ``ref_other``.
