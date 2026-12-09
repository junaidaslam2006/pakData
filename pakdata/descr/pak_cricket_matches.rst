.. _pak_cricket_matches_dataset:

Pakistan cricket matches: men's internationals and the Pakistan Super League
-----------------------------------------------------------------------------

Cricsheet is a volunteer project that publishes ball-by-ball records of cricket matches
as open data. This dataset takes two of its downloads, every men's international that
Pakistan played (Tests, ODIs and T20Is) and every Pakistan Super League (PSL) match, and
sums the deliveries up to one row per match: where and when it was played, the toss,
the runs, wickets and legal balls of each innings, the result and the player of the
match. International rows also say how the match went for Pakistan.

**Data Set Characteristics:**

:Number of Instances: 1,237 matches: 166 Tests, 424 ODIs and 290 T20Is involving Pakistan's men's team, plus 357 PSL matches
:Number of Attributes: 13 features (7 categorical, 6 numeric) + target; the frame has 50 columns
:Default target: ``first_innings_runs`` (runs scored in the first innings of the match, including extras)
:Time coverage: Tests from 2002-12-26, ODIs from 2003-02-11, T20Is from 2006-08-28 (Pakistan's first T20I) and PSL from its first season (2016-02-04), all up to the snapshot; the latest match is the Sri Lanka v Pakistan Test of 2026-11-17
:Geographic coverage: matches in 27 host countries; Pakistan hosted 428 matches and the United Arab Emirates 283 (Pakistan's "home" internationals of 2009-2019 and the first PSL seasons were played there). The data is not by province, so there is no ``province`` column.
:Source: Cricsheet (https://cricsheet.org/, Stephen Rushe), JSON match data version 1.3.0, files https://cricsheet.org/downloads/pakistan_male_json.zip (880 Pakistan men's matches) and https://cricsheet.org/downloads/psl_json.zip (357 PSL matches); download listing https://cricsheet.org/downloads/ ; format https://cricsheet.org/format/json/
:License: Open Data Commons Attribution License v1.0 (ODC-BY 1.0), http://opendatacommons.org/licenses/by/1.0/ , as stated on https://cricsheet.org/licensing/ and in the LICENSE.txt shipped in each zip. Attribution is required: any public use or redistribution of this table, or of works produced from it, must credit Cricsheet and make the ODC-BY licence clear. (Only Cricsheet's XML match data is CC BY 4.0; this dataset uses the JSON data.)
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Match identity and setting:

- ``match_id`` (int): Cricsheet's match id (the JSON file name), unique
- ``competition`` (category): ``Test``, ``ODI``, ``T20I`` (Pakistan internationals) or ``PSL``
- ``event_name`` (str): tournament or series name as given by Cricsheet (missing for 12 bilateral internationals)
- ``season`` (str): Cricsheet's season label, for example ``2017`` or ``2015/16``. The PSL playoffs of November 2020 are labelled ``2020/21`` by Cricsheet, not ``2019/20``.
- ``start_date`` (date): first day of the match
- ``year`` (int): calendar year of ``start_date``
- ``match_days`` (int): number of dates listed for the match (1 for most limited-overs games; up to 5 for Tests; 2 for two ODIs that used a reserve day)
- ``venue`` (str): ground name as spelled by Cricsheet (the same ground can appear under two spellings)
- ``city`` (category): city as given by Cricsheet; missing for 194 matches, where Cricsheet gives only the venue
- ``host_country`` (category): country the match was played in. Added by pakdata from ``city`` (or from the venue name when the city is missing) with a hand-written lookup in the build script. West Indies venues are listed by island nation, and Cardiff as Wales. No row is missing.
- ``played_in_pakistan`` (0/1): 1 when ``host_country`` is Pakistan. Geography only: Pakistan's designated home series in the UAE count as 0.
- ``team1``, ``team2`` (str): the two teams in Cricsheet's order (no meaning to the order)
- ``opponent`` (category): Pakistan's opponent in internationals; missing for PSL rows

Toss:

- ``toss_winner`` (category), ``toss_decision`` (category: ``bat`` or ``field``)
- ``pakistan_won_toss`` (0/1): internationals only, missing for PSL rows
- ``batting_first`` (category): team that batted in the first innings
- ``pakistan_batted_first`` (0/1): internationals only, missing for PSL rows

Format:

- ``overs_per_side`` (overs): scheduled overs per innings, 50 or 20; missing for Tests
- ``balls_per_over`` (balls): always 6 in this snapshot

Innings totals, for ``<n>`` in ``first``, ``second``, ``third``, ``fourth`` (third and fourth innings exist only in Tests):

- ``<n>_innings_runs`` (runs): total runs, extras and penalty runs included
- ``<n>_innings_wickets`` (wickets): number of dismissals (retired out counts; retired hurt and retired not out do not, as the batter may return)
- ``<n>_innings_balls`` (balls): legal deliveries bowled (wides and no-balls not counted)
- ``<n>_innings_declared`` (0/1): the batting side declared
- ``second_innings_target_runs``, ``second_innings_target_overs`` (runs, overs): the chasing side's target as recorded by Cricsheet; for rain-affected limited-overs games this is the revised (Duckworth-Lewis-Stern) target. Missing for Tests and for matches with no chase.
- ``innings_count`` (int): number of innings played, super overs excluded
- ``super_over`` (bool): the match had a super over (super-over runs are not in any innings column)

Result:

- ``result`` (category): ``win``, ``draw``, ``tie`` or ``no result``
- ``result_method`` (category): ``D/L`` (rain rule) or ``Awarded``; otherwise missing
- ``winner`` (category): winning team. For ties decided by a super over or bowl-out it is the team that won the decider; missing for draws, no results and two undecided ties.
- ``win_by_runs`` (runs), ``win_by_wickets`` (wickets): margin; exactly one of them is filled for each decided match except the awarded Oval Test of 2006
- ``win_by_innings`` (0/1): the winner won by an innings (Tests); missing when there is no winner
- ``pakistan_result`` (category): Pakistan's view of the result, ``win``, ``loss``, ``draw``, ``tie`` or ``no result``; missing for PSL rows. A tie decided by a super over or bowl-out stays a ``tie``.
- ``pakistan_won`` (0/1): 1 if Pakistan won, 0 for a loss, draw or tie; missing for no results and PSL rows
- ``player_of_match`` (str): player(s) of the match, separated by ``; `` when shared; missing for 28 matches

**Default task and leakage guard:** regression of ``first_innings_runs``, the total of the
side batting first, from what is known before the first ball: competition, year, city,
host country, opponent, the toss and who bats first. The identifiers and names
(``match_id``, ``event_name``, ``season``, ``start_date``, ``venue``, ``team1``, ``team2``) stay
in ``frame`` but not in ``X``. So does everything that is only known during or after
the first innings: the rest of the first innings (wickets, balls, declared), all later
innings, the chase target (first-innings runs + 1, or a revised rain target),
``match_days``, ``innings_count``, ``super_over``, the result columns and the player of the
match.

As a sanity check, 5-fold cross-validated (shuffled, ``random_state=0``) scores on
one-hot-encoded features are R^2 = 0.45 / MAE = 48.1 runs for Ridge and R^2 = 0.45 /
MAE = 46.2 runs for RandomForestRegressor. The naive baseline that predicts the mean
first-innings total of the match's competition (Test 335, ODI 253, PSL 169, T20I 155)
scores R^2 = 0.45 / MAE = 47.3 runs; predicting the overall mean gives R^2 = 0.00 /
MAE = 69.3. In other words the format explains almost all of what these pre-match
features can explain, and the models barely beat the per-format mean: totals depend
mostly on the pitch, weather and form, which are not in the data. Treat this as an
honest, hard task, and consider modelling each format separately.

If you pick another target with ``target=...``, remove the columns derived from it
yourself. For example, with ``target="pakistan_won"`` or ``target="pakistan_result"``, drop
``result``, ``winner``, ``win_by_*``, ``pakistan_result``/``pakistan_won`` and probably the later
innings, and filter out the PSL rows (their target is missing).

**How it was built:** ``scripts/build_pak_cricket_matches.py`` takes these steps:

1. Fetch https://cricsheet.org/licensing/ and check that it still names the Open Data
   Commons Attribution License.
2. Download ``pakistan_male_json.zip`` and ``psl_json.zip`` from cricsheet.org (with a
   descriptive User-Agent, retries, a timeout and pauses between requests) and print each
   zip's README summary.
3. Keep every Pakistan men's international match (``match_type`` Test, ODI or T20, team type
   international; all 880 files qualified) and every PSL match (all 357 files).
4. For each match, read the match information and sum each innings' deliveries into runs,
   wickets and legal balls. Super-over innings are not counted.
5. Add ``competition``, ``year``, ``host_country`` (hand-written city/venue lookup; every match
   matched), ``played_in_pakistan`` and the Pakistan-perspective columns.
6. Sort by start date and match id and write the gzipped CSV.

The ball-by-ball data (about 714,000 deliveries) is not included, to keep the file
small (50 KB); download it from Cricsheet if you need it. No values are imputed or
added beyond the derived columns listed above.

**Caveats and known biases:**

- **Not every match.** Cricsheet's international coverage starts around 2002-2005, so
  earlier Pakistan matches (1952-2002) are absent, and a few later matches may be missing.
  Cricsheet also withholds every match involving the Afghanistan men's team (18
  Pakistan matches in this snapshot, see https://cricsheet.org/withheld-matches), so
  Afghanistan never appears as an opponent. The first PSL season (2015/16) has 23 matches
  here, one fewer than the 24 that were scheduled.
- **Scored data, not official scorecards.** Totals are summed from Cricsheet's
  ball-by-ball records. Four innings show one legal ball more than the scheduled maximum
  (121 balls in a 20-over innings or 301 in a 50-over innings), kept as published.
- **Rain and abandoned games.** Shortened matches are in the data as they happened: 16
  matches have no second innings, 43 were decided or reduced under the D/L method and 20
  ended without a result. A few very low first-innings totals (the minimum is 2 runs) come
  from rain-abandoned games. Filter on ``result`` and ``first_innings_balls`` if you need
  complete innings.
- **Draws are not losses.** ``pakistan_won`` puts draws and ties with losses (0). Use
  ``pakistan_result`` for the full picture; Pakistan's Test record here is 58 won, 76 lost,
  32 drawn.
- **Host country is a lookup.** ``host_country`` was added by pakdata from Cricsheet's
  city or venue text, not taken from the source. Venue names are not standardised.
- **Teams change.** PSL franchises have joined over time (six teams from 2018, eight in
  2026, when Hyderabad Kingsmen and Rawalpindiz appear), so team names are not stable
  categories across seasons.
- **Players are public figures** named only in ``player_of_match``.

**Suggested tasks:**

1. Beginner regression: predict ``first_innings_runs`` for one format (for example
   ``competition == "PSL"`` or ``"ODI"``) and compare with the per-format mean baseline.
2. Classification: predict ``pakistan_won`` for limited-overs internationals from opponent,
   host country, toss and batting first. Drop PSL rows and the result columns.
3. Does the toss matter? Compare win rates by ``toss_decision`` and ``batting_first`` across
   formats, with confidence intervals.
4. Time series: track average PSL and T20I first-innings totals by year, and test whether
   scoring has risen since 2016.
5. Home advantage: compare Pakistan's results by ``host_country``, including the decade of
   "home" matches in the UAE.

**Citation / attribution:**

Match data from Cricsheet (https://cricsheet.org/), compiled by Stephen Rushe, files
``pakistan_male_json.zip`` and ``psl_json.zip`` from https://cricsheet.org/downloads/,
retrieved 2026-12-08. Made available under the Open Data Commons Attribution License
v1.0 (ODC-BY 1.0), http://opendatacommons.org/licenses/by/1.0/ (see
https://cricsheet.org/licensing/). Changes made by pakdata: ball-by-ball data summed to
innings totals, one row per match, Pakistan-perspective and host-country columns added
(snapshot 2026.12).
