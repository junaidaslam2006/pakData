.. _pak_films_dataset:

Pakistani films in Wikidata: release year, language, genres, director and duration
-----------------------------------------------------------------------------------

Pakistan's film industry began in 1948 with *Teri Yaad*. It grew into Urdu-language
"Lollywood" in Lahore, a large Punjabi-language action cinema, smaller Pashto and Sindhi
cinemas, and, until 1971, Bangla-language films made in East Pakistan. Wikidata, the free
knowledge base behind Wikipedia, records many of these films as structured data, entered by
volunteers. This dataset is a snapshot of every Wikidata item that is a film with
country of origin Pakistan: one row per film, with its release year and date, original
language(s), genre(s), director(s), running time, and a few counts that describe how well the
film is documented.

**Data Set Characteristics:**

:Number of Instances: 733 films (every Wikidata item with instance of (P31) film (Q11424) and country of origin (P495) Pakistan (Q843) on 2026-12-08)
:Number of Attributes: 9 features (2 categorical, 7 numeric) + target; the frame has 20 columns
:Default target: ``release_year`` (year of the film's earliest publication date; missing for 149 films)
:Time coverage: release years 1948-2025 (584 films have a release year; 270 have an exact release date)
:Geographic coverage: films with Pakistan as a country of origin, including 34 international co-productions and pre-1971 East Pakistan (now Bangladesh) productions. There is no province column: Wikidata does not record where a film was made consistently.
:Source: Wikidata (https://www.wikidata.org/), Wikimedia Foundation. Film list from the Wikidata Query Service (https://query.wikidata.org/sparql) with the query ``SELECT DISTINCT ?film WHERE { ?film wdt:P31 wd:Q11424 ; wdt:P495 wd:Q843 . }``; statements, labels and sitelinks of each film from the Wikidata API, ``action=wbgetentities`` (https://www.wikidata.org/w/api.php)
:License: Creative Commons CC0 1.0 Universal public domain dedication, https://creativecommons.org/publicdomain/zero/1.0/ (all structured data in Wikidata's main namespace, see https://www.wikidata.org/wiki/Wikidata:Licensing). No attribution or share-alike obligation; pakdata credits Wikidata and its contributors anyway.
:Snapshot: 2026.12 (retrieved 2026-12-08). Wikidata changes daily; each row's ``wikidata_revision_id`` names the exact item revision that was read (highest: 2579175162).

**Columns:**

Identifiers and text (kept in ``frame``, not features):

- ``wikidata_qid`` (str): Wikidata item id, e.g. ``Q7702400``; the item page is https://www.wikidata.org/wiki/<qid>
- ``wikidata_revision_id`` (int): revision of the item that was read; view it at https://www.wikidata.org/w/index.php?oldid=<id>
- ``title`` (str): English label. Three films have no English label; they use the first label available (en-gb, en-ca, ur, pa, then any language).
- ``title_ur`` (str): Urdu label, in Urdu script (missing for 261 films)
- ``release_date`` (date): earliest publication date (P577) given to the day, kept only if it falls in ``release_year`` (missing for 463 films)
- ``release_month`` (1-12): month of ``release_date`` (missing for 463 films)
- ``original_languages`` (str): every original language (P364), English labels joined with `` | `` in Wikidata statement order (missing for 179 films)
- ``genres`` (str): every genre (P136), joined with `` | `` in statement order (missing for 357 films)
- ``directors`` (str): every director (P57), joined with `` | `` (missing for 319 films)
- ``countries_of_origin`` (str): every country of origin (P495), joined with `` | ``; always contains Pakistan

Target:

- ``release_year`` (year): year of the earliest publication date (P577) at year, month or day precision (missing for 149 films)

Features:

- ``original_language`` (category): the first original language in statement order, i.e. the one the editors listed first (missing for 179 films). Counts: Urdu 306, Punjabi 180, Bangla 26, English 17, Sindhi 8, Pashto 6, 11 other languages with one film each.
- ``n_original_languages`` (count): number of original languages (0 when none is recorded)
- ``primary_genre`` (category): the first genre in statement order (missing for 357 films). Most common: action film 116, drama film 66, romantic comedy 20.
- ``n_genres`` (count): number of genres (0-4)
- ``n_directors`` (count): number of directors recorded (0 when none is recorded)
- ``duration_min`` (minutes): running time (P2047). Only 94 films have one; if a film has several (different cuts), the first is kept.
- ``n_cast_members`` (count): number of cast member (P161) statements in Wikidata. This is how many actors volunteers have entered, not the real cast size (0 for 303 films).
- ``n_countries_of_origin`` (count): number of countries of origin; above 1 for the 34 co-productions
- ``n_wikipedia_articles`` (count): number of Wikipedia language editions with an article about the film on the retrieval date (0-19)

**Default task and leakage guard:** regression of ``release_year``: estimate when a film was
released from its language, genre, running time and how well it is documented. Drop the 149
rows with a missing target first. Ten columns are kept in ``frame`` but left out of ``X``:

- ``wikidata_qid``, ``wikidata_revision_id``, ``title``, ``title_ur`` and ``directors`` are identifiers, names or free text.
  The QID and the revision id also leak the target indirectly, because newer films tend to get newer items.
- ``release_date`` and ``release_month`` come from the same publication-date statement as the target.
- ``original_languages``, ``genres`` and ``countries_of_origin`` are `` | ``-separated lists.
  Turn them into features yourself, for example
  ``frame["genres"].str.get_dummies(sep=" | ")``.

As a sanity check, 5-fold cross-validated HistGradientBoostingRegressor (native categorical
support) on the 9 features of the 584 dated films reaches a mean absolute error of 12.8 years
(R^2 = 0.28). The naive baseline, always predicting the median year, has a mean absolute error
of 18.2 years (R^2 = -0.01). Adding one-hot genres (genres used by 10 or more films) barely
helps (MAE 12.7). The signal is real but weak: language separates the eras (Bangla and
Sindhi films are all before 1972, Punjabi films peak in the 1970s-1990s), and recent films
have more Wikipedia articles, durations and cast entries.

Other targets with ``target=...``:

- ``target="original_language"`` gives a classification task. ``target_names`` lists the 17
  languages. Keep only the films with a known language, and probably only Urdu and Punjabi
  (486 films); the other classes are tiny. On that two-class subset the same
  gradient-boosting setup reaches 0.85 accuracy (0.83 balanced accuracy), against 0.63 for
  always predicting Urdu. ``n_original_languages`` stays a feature; it is 0 exactly when the
  language is missing, so it only helps if you keep rows with a missing target.
- ``target="n_wikipedia_articles"`` is a regression of how widely a film is covered.
  ``release_year`` then stays among the features.
- ``target="duration_min"`` has only 94 labelled rows.

**How it was built:** ``scripts/build_pak_films.py`` takes these steps:

1. Ask the Wikidata API for its licence statement (``meta=siteinfo``, ``siprop=rightsinfo``) and stop if it no longer says CC0.
2. Run the SPARQL query above on the Wikidata Query Service to get the 733 film QIDs.
3. Download the labels, statements, sitelinks and revision ids of the films with ``wbgetentities``, 50 items per request. The script pauses 1 second between requests and retries with back-off when the server rate-limits it.
4. Download the English labels of the 314 languages, genres, directors and countries that the films refer to.
5. Drop deprecated statements and "unknown value" / "no value" statements. Put "preferred" statements first (no film in this snapshot has one), then keep Wikidata's statement order.
6. Flatten each film to one row. List columns are joined with `` | ``. The primary language and genre are the first value. ``release_year`` is the earliest publication date; ``release_date`` is the earliest day-precision date. Durations must be in minutes (checked). Wikipedia articles are counted from sitelinks.
7. Check that QIDs are unique and that every film has Pakistan as a country of origin. Sort by release year and QID, and write the gzipped CSV.

No value is imputed, corrected or added. Everything missing in Wikidata is missing here.

**Caveats and known biases:**

- **Crowd-sourced and incomplete.** Wikidata records only some Pakistani films, mostly
  films with a Wikipedia article. Pakistan has produced several thousand feature films,
  so these 733 are a small sample, and not a random one. Recent films (2013-2019) and
  famous classics are over-represented. The many Punjabi and Pashto films of the
  1970s-1990s are under-represented, and 2020-2021 (COVID-19 cinema closures) has only
  3 films.
- **Many missing values.** release year: 149 missing; original language: 179; genre: 357;
  director: 319; duration: 639. Missingness is not random. Films without a release year
  are mostly also without a language (95 of 149), so dropping rows changes the sample.
- **The "primary" values are an editing convention.** "Primary" means listed first by
  Wikidata editors, not the dominant language or genre of the film. Some entries are
  questionable. For example, *Khuda Kay Liye* (2007) is listed only as English, although
  much of it is in Urdu, and *Aaina aur Soorat* (1974) lists Haryanvi first. Values are
  kept as published.
- **Genre labels are uneven.** Similar genres appear under several labels (``romantic
  comedy`` and ``romantic comedy film``; ``History`` with a capital letter). Some items are
  documentaries or short films; the shortest running time is 2 minutes (*The Land of
  Skulls*).
- **"Pakistan" includes East Pakistan before 1971.** The 26 Bangla-language films
  (1956-1971) are East Pakistan productions, made in what is now Bangladesh; some Urdu
  films of that era were made there too. Co-productions with India, Bangladesh, Iran,
  Turkey, the United States and others are included when Pakistan is one of the
  countries of origin.
- **Counts measure documentation, not the film.** ``n_cast_members`` and
  ``n_wikipedia_articles`` describe how much volunteers have written. They reflect the
  retrieval date, not the release date, so they carry information from after release.
- **Scope of "film".** Only items typed directly as film (Q11424) are included. A few
  Pakistani items typed only as a subclass (for example 5 television films and 4 short
  films in the snapshot) are not.

**Suggested tasks:**

1. Beginner regression: predict ``release_year`` with a gradient-boosting model, compare it
   with the median baseline, and look at which features matter (language, Wikipedia
   coverage).
2. Classification: ``target="original_language"`` restricted to Urdu vs Punjabi, with
   one-hot genres from ``genres``. Discuss class imbalance and why ``title`` is excluded
   (Punjabi titles such as "Jatt" give the answer away).
3. Multi-label classification: predict the set of genres
   (``genres.str.get_dummies(sep=" | ")``) from language, year and duration, and compare it
   with predicting only ``primary_genre``.
4. Missing-data analysis: model whether a film has a known director or duration from its
   year and Wikipedia coverage, and discuss how missing-not-at-random data biases the other
   tasks.
5. Exploratory: plot films per year by language to show the Bangla era ending in 1971 and
   the post-2013 revival.

**Citation / attribution:**

Wikidata contributors. Items with instance of (P31) film (Q11424) and country of origin
(P495) Pakistan (Q843), retrieved 2026-12-08 from Wikidata (https://www.wikidata.org/) via
the Wikidata Query Service (https://query.wikidata.org/) and the Wikidata API; per-film item
revision ids are kept in the ``wikidata_revision_id`` column. Wikidata structured data is
released under Creative Commons CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/;
https://www.wikidata.org/wiki/Wikidata:Licensing). No attribution is legally required.
Changes made by pakdata: statements flattened to one row per film, multi-valued properties
joined with " | ", counts derived (snapshot 2026.12).
