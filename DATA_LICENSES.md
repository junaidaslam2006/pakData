# Data licenses

The pakdata **source code** is released under the MIT License (see `LICENSE`).
The **data files** in `pakdata/data/` are NOT covered by MIT. Each one keeps the license of its original
source, as listed below. The full attribution text for each is in its data card (`pakdata/descr/<name>.rst`)
and in `load_<name>().citation`.

| File | Source | License | Obligations |
|---|---|---|---|
| `pak_weather.csv.gz` | Open-Meteo Historical Weather API; ERA5 (Copernicus Climate Change Service / ECMWF) | CC BY 4.0 | Attribution; state changes |
| `pak_air_quality.csv.gz` | Open-Meteo Air Quality API; CAMS (Copernicus Atmosphere Monitoring Service); ERA5 | CC BY 4.0 | Attribution; state changes |
| `pak_census_districts.csv.gz` | Pakistan Bureau of Statistics, 7th Population and Housing Census 2023 | PBS open government licence, Tier 1 "Open Aggregate" (reuse with attribution) | Attribution |
| `pak_economy.csv.gz` | World Bank, World Development Indicators | CC BY 4.0 | Attribution |
| `pak_crops.csv.gz` | FAO, FAOSTAT Crops and livestock products (QCL) | CC BY 4.0 + FAO database terms of use | Attribution; no implied FAO endorsement |
| `pak_earthquakes.csv.gz` | U.S. Geological Survey, ANSS ComCat | U.S. Public Domain | Credit requested ("courtesy of the U.S. Geological Survey") |
| `pak_floods_2022.csv.gz` | UNOSAT (UNITAR), via the Humanitarian Data Exchange | **CC BY-SA 4.0** | Attribution; **share-alike** for redistributed or modified copies of this file |
| `pak_cities.csv.gz` | GeoNames | CC BY 4.0 | Attribution |
| `pak_child_women_indicators.csv.gz` | UNICEF Data Warehouse SDMX API (https://sdmx.data.unicef.org/), dataflows UNICEF,CME,1.0 (UN IGME child mortality estimates) and UNICEF,GLOBAL_DATAFLOW,1.0 (cross-sector indicators), country PAK | CC BY 3.0 IGO | Attribution; state changes; no implied endorsement by the organisation |
| `pak_conflict_events.csv.gz` | Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset (GED) Global version 26.1, https://ucdp.uu.se/downloads/ | CC BY 4.0 | Attribution; state changes |
| `pak_cricket_matches.csv.gz` | Cricsheet (cricsheet.org), Pakistan men's and Pakistan Super League JSON match data | ODC-BY 1.0 | Attribution |
| `pak_dengue.csv.gz` | OpenDengue project V1.3.1 (Dengue Mapping and Modelling Group, LSHTM), highest temporal resolution extract, compiled from Pakistan MoH/NIH and FELTP bulletins, WHO EMRO bulletins, the WHO Global Dengue Dashboard and published papers | CC BY 4.0 | Attribution; state changes |
| `pak_disaster_displacement.csv.gz` | Internal Displacement Monitoring Centre (IDMC), Global Internal Displacement Database (GIDD), disaster events for Pakistan, via HDX (idmc-idp-data-pak) | CC BY 3.0 IGO | Attribution; state changes; no implied endorsement by the organisation |
| `pak_electricity_mix.csv.gz` | Ember, Yearly Electricity Data (global release, updated 1 Dec 2026), https://ember-energy.org/data/yearly-electricity-data/ | CC BY 4.0 | Attribution; state changes |
| `pak_emission_sources.csv.gz` | Climate TRACE coalition, public API v7 (https://api.climatetrace.org/v7/sources), data portal https://climatetrace.org/data | CC BY 4.0 | Attribution; state changes |
| `pak_films.csv.gz` | Wikidata (Wikimedia Foundation): items that are an instance of film (Q11424) with country of origin Pakistan (Q843), via the Wikidata Query Service and API | CC0 1.0 | None (credit appreciated) |
| `pak_food_prices.csv.gz` | World Food Programme (WFP) VAM food price database, 'Pakistan - Food Prices', via HDX (underlying sources: FAO FPMA/GIEWS and Pakistan Bureau of Statistics) | CC BY 3.0 IGO | Attribution; state changes; no implied endorsement by the organisation |
| `pak_gender_indicators.csv.gz` | World Bank, Gender Statistics database (API source 14) | CC BY 4.0 | Attribution; state changes |
| `pak_glof_events.csv.gz` | Steiner, J. and Shrestha, F.: HMAGLOFDB, High Mountain Asia Glacial Lake Outburst Flood Database, release v1.3.0 (Zenodo, 2026), Pakistan rows; described in Shrestha et al. (2023), ESSD 15, 3941 | CC BY 4.0 | Attribution; state changes |
| `pak_hdi_gender_panel.csv.gz` | UNDP Human Development Report Office (HDRO), Human Development Report 2026, composite indices complete time series (HDR26_Composite_indices_complete_time_series.csv) | CC BY 3.0 IGO | Attribution; state changes; no implied endorsement by the organisation |
| `pak_health_indicators.csv.gz` | World Health Organization, Global Health Observatory (GHO) OData API (https://ghoapi.azureedge.net/api/), country PAK | CC BY 4.0 | Attribution; state changes |
| `pak_macro_monthly.csv.gz` | World Bank, Global Economic Monitor (GEM), World Bank Indicators API source 15 | CC BY 4.0 | Attribution; state changes |
| `pak_pashto_roman.csv.gz` | Junaid Ahmad, transliteration map (translit.json) from the author's own Roman-Pashto typing app; prepared by the author with AI assistance | CC BY 4.0 | Attribution; state changes |
| `pak_urdu_voice.csv.gz` (and the audio from `fetch_pak_urdu_voice_audio`) | Junaid Ahmad, own recordings (single speaker); sentences prepared with AI assistance | CC BY 4.0 | Attribution; state changes |
| `pak_population_projections.csv.gz` | United Nations, Department of Economic and Social Affairs, Population Division: World Population Prospects 2024, demographic indicators, medium variant | CC BY 3.0 IGO | Attribution; state changes; no implied endorsement by the organisation |
| `pak_river_discharge.csv.gz` | Copernicus Emergency Management Service (CEMS), Global Flood Awareness System (GloFAS) v4 river discharge, via the Open-Meteo Flood API | CEMS-FLOODS datasets licence (free redistribution with source notice); Open-Meteo CC BY 4.0 | Source notice "Contains modified Copernicus Emergency Management Service information [2026]"; credit Open-Meteo |
| `pak_roman_urdu_hate_speech.csv.gz` | RUHSOLD, Rizwan, Shakeel and Karim (EMNLP 2020), https://github.com/haroonshakeel/roman_urdu_hate_speech | MIT | Keep the copyright and licence notice |
| `pak_roman_urdu_sentiment.csv.gz` | UCI Machine Learning Repository: Roman Urdu Data Set (id 458, Zareen Sharf) and Roman Urdu Sentiment Analysis Dataset, RUSAD (id 854, Khawar Mehmood, Daryl Essam, Muhammad Kamran Malik) | CC BY 4.0 | Attribution; state changes |
| `pak_solar_radiation.csv.gz` | World Bank / ESMAP, 'Pakistan - Solar Radiation Measurement Data' (quality-controlled 10-minute station data, measured by CSP Services GmbH), via ENERGYDATA.info | CC BY 4.0 | Attribution; state changes |
| `pak_subnational_poverty.csv.gz` | World Bank, Subnational Poverty and Inequality Database (SPID), version AM26 (September 2026), from the PIHS 2001 and HIES 2004-2024 household surveys | CC BY 4.0 | Attribution; state changes |
| `pak_topic_3lang.csv.gz` | SIB-200 (Adelani et al., EACL 2024), Hugging Face Hub Davlan/sib200, subsets urd_Arab, pbt_Arab, snd_Arab; sentences from FLORES-200 (NLLB Team, Meta AI) | **CC BY-SA 4.0** | Attribution; **share-alike** for redistributed or modified copies of this file |
| `pak_trade_partners.csv.gz` | The Growth Lab at Harvard University, International Trade Data (SITC, Rev. 2), Harvard Dataverse doi:10.7910/DVN/H8SFD2 (cleaned UN Comtrade data); partner names and regions from Growth Lab Classifications Data, doi:10.7910/DVN/3BAL1O | CC0 1.0 | None (credit appreciated) |
| `pak_urban_centres.csv.gz` | European Commission, Joint Research Centre (JRC), GHS Urban Centre Database GHS-UCDB R2024A V1-2 ('Stats in the City'), Central and Southern Asia package | CC BY 4.0 | Attribution; state changes |

Data values have been cleaned and reshaped by the build scripts in `scripts/`, but they have not been altered.
Each data card describes the changes, such as unit conversions, aggregation and dropped rows.
