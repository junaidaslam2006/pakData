from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_cricket_matches",
    title=(
        "Pakistan cricket matches: men's Tests, ODIs and T20Is plus every Pakistan Super "
        "League match, one row per match (Cricsheet)"
    ),
    task="regression",
    default_target="first_innings_runs",
    source="Cricsheet (cricsheet.org), Pakistan men's and Pakistan Super League JSON match data",
    license="ODC-BY 1.0",
    version="2026.12",
    # Identifiers, names and raw dates, then everything that is only known once the first
    # innings (the default target) is under way or over: the rest of the first innings,
    # the later innings, the chase target (= first-innings runs + 1, or a DLS revision),
    # match length, the result and the player of the match.
    exclude_from_features=(
        "match_id", "event_name", "season", "start_date", "venue", "team1", "team2",
        "first_innings_wickets", "first_innings_balls", "first_innings_declared",
        "second_innings_runs", "second_innings_wickets", "second_innings_balls",
        "second_innings_declared",
        "third_innings_runs", "third_innings_wickets", "third_innings_balls",
        "third_innings_declared",
        "fourth_innings_runs", "fourth_innings_wickets", "fourth_innings_balls",
        "fourth_innings_declared",
        "second_innings_target_runs", "second_innings_target_overs",
        "match_days", "innings_count", "super_over",
        "result", "result_method", "winner", "win_by_runs", "win_by_wickets", "win_by_innings",
        "pakistan_result", "pakistan_won", "player_of_match",
    ),
    parse_dates=("start_date",),
    # kept as features: competition, year, city, host_country, played_in_pakistan, opponent,
    # toss_winner, toss_decision, pakistan_won_toss, batting_first, pakistan_batted_first,
    # overs_per_side, balls_per_over (all known before the first ball).
    categorical=(
        "competition", "city", "host_country", "opponent", "toss_winner", "toss_decision",
        "batting_first", "result", "result_method", "winner", "pakistan_result",
    ),
    citation=(
        "Match data from Cricsheet (https://cricsheet.org/), compiled by Stephen Rushe, "
        "files pakistan_male_json.zip and psl_json.zip from https://cricsheet.org/downloads/, "
        "retrieved 2026-12-08. Made available under the Open Data Commons Attribution License "
        "v1.0 (ODC-BY 1.0), http://opendatacommons.org/licenses/by/1.0/ "
        "(see https://cricsheet.org/licensing/). Changes: ball-by-ball data summed to innings "
        "totals, one row per match, Pakistan-perspective and host-country columns added "
        "(pakdata snapshot 2026.12)."
    ),
)

load_pak_cricket_matches = make_loader(INFO)
