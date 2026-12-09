import pandas as pd

from pakdata import load_pak_cricket_matches

LEAKS = [
    "first_innings_wickets", "first_innings_balls", "first_innings_declared",
    "second_innings_runs", "second_innings_target_runs", "second_innings_target_overs",
    "third_innings_runs", "fourth_innings_runs", "match_days", "innings_count", "super_over",
    "result", "winner", "win_by_runs", "win_by_wickets", "win_by_innings",
    "pakistan_result", "pakistan_won", "player_of_match",
]
IDS = ["match_id", "event_name", "season", "start_date", "venue", "team1", "team2"]


def test_shapes_and_types():
    b = load_pak_cricket_matches(as_frame=True)
    assert b.frame.shape == (1237, 50)
    assert b.target.name == "first_innings_runs"
    assert b.target_names == ["first_innings_runs"]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "ODC-BY" in b.citation and "Cricsheet" in b.citation
    f = b.frame
    assert pd.api.types.is_datetime64_any_dtype(f["start_date"])
    for col in ["competition", "host_country", "opponent", "toss_decision", "result"]:
        assert isinstance(f[col].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(f["first_innings_runs"])
    assert "province" not in f.columns


def test_no_leakage_columns_in_features():
    b = load_pak_cricket_matches(as_frame=True)
    for col in LEAKS + IDS + ["first_innings_runs"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 13


def test_return_X_y_and_other_targets():
    X, y = load_pak_cricket_matches(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 1237
    X, y = load_pak_cricket_matches(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    b = load_pak_cricket_matches(target="pakistan_result", as_frame=True)
    assert b.target_names == ["draw", "loss", "no result", "tie", "win"]


def test_coverage_and_counts():
    f = load_pak_cricket_matches(as_frame=True).frame
    assert f["match_id"].is_unique
    assert f["competition"].value_counts().to_dict() == {"ODI": 424, "PSL": 357, "T20I": 290, "Test": 166}
    intl = f[f["competition"] != "PSL"]
    assert ((intl["team1"] == "Pakistan") | (intl["team2"] == "Pakistan")).all()
    assert intl["opponent"].notna().all() and (intl["opponent"] != "Pakistan").all()
    # Cricsheet withholds matches involving the Afghanistan men's team
    assert "Afghanistan" not in set(intl["opponent"].astype(str))
    psl = f[f["competition"] == "PSL"]
    assert psl["opponent"].isna().all() and psl["pakistan_won"].isna().all()
    assert f["start_date"].min() == pd.Timestamp("2002-12-26")
    assert f["start_date"].max() == pd.Timestamp("2026-11-17")
    assert f["host_country"].notna().all()
    # early PSL seasons were played in the UAE, all from 2021/22 on in Pakistan
    assert (psl.loc[psl["season"] == "2015/16", "host_country"] == "United Arab Emirates").all()
    assert (psl.loc[psl["season"] == "2021/22", "played_in_pakistan"] == 1).all()
    # Pakistan's Test record in the snapshot: 58 won, 76 lost, 32 drawn
    tests = f[f["competition"] == "Test"]["pakistan_result"].value_counts()
    assert (tests["win"], tests["loss"], tests["draw"]) == (58, 76, 32)


def test_values_plausible():
    f = load_pak_cricket_matches(as_frame=True).frame
    lim = f[f["competition"] != "Test"]
    assert (lim["first_innings_wickets"] <= 10).all()
    # 4 innings have one legal ball more than the scheduled maximum (an over of 7 balls
    # in the source, kept as published and documented in the data card)
    over = lim["first_innings_balls"] - lim["overs_per_side"] * 6
    assert (over <= 1).all() and (over == 1).sum() == 4
    assert lim["third_innings_runs"].isna().all()
    assert f.loc[f["competition"] == "Test", "overs_per_side"].isna().all()
    won = f[f["result"] == "win"]
    assert (won["win_by_runs"].notna() ^ won["win_by_wickets"].notna()
            | (won["result_method"] == "Awarded")).all()
    # limited-overs wins by runs: margin = first-innings runs - second-innings runs
    by_runs = won[won["win_by_runs"].notna()
                  & (won["winner"].astype(str) == won["batting_first"].astype(str))
                  & (won["innings_count"] == 2)]
    diff = by_runs["first_innings_runs"] - by_runs["second_innings_runs"]
    # exact except the 14 rain-affected matches settled by Duckworth-Lewis(-Stern)
    assert len(by_runs) == 497
    assert (by_runs.loc[diff != by_runs["win_by_runs"], "result_method"] == "D/L").sum() == 14
    assert (diff != by_runs["win_by_runs"]).sum() == 14


def test_known_matches():
    f = load_pak_cricket_matches(as_frame=True).frame.set_index("match_id")
    # 2017 ICC Champions Trophy final, The Oval: Pakistan 338/4 beat India by 180 runs
    m = f.loc[1022375]
    assert (m["first_innings_runs"], m["first_innings_wickets"]) == (338, 4)
    assert m["winner"] == "Pakistan" and m["win_by_runs"] == 180
    assert m["player_of_match"] == "Fakhar Zaman" and m["host_country"] == "England"
    # 2009 World T20 final, Lord's: Pakistan beat Sri Lanka by 8 wickets
    m = f.loc[356017]
    assert m["winner"] == "Pakistan" and m["win_by_wickets"] == 8
    assert m["second_innings_runs"] == 139
    # 2007 World T20, Durban: tie with India, decided by a bowl-out
    m = f.loc[287862]
    assert m["result"] == "tie" and m["winner"] == "India" and m["first_innings_runs"] == 141
    # 2006 Oval Test awarded to England
    assert f.loc[225258, "result_method"] == "Awarded" and f.loc[225258, "winner"] == "England"
    # Karachi 2009: Sri Lanka 644/7d, Pakistan 765/6d, drawn
    m = f.loc[388993]
    assert (m["first_innings_runs"], m["second_innings_runs"]) == (644, 765)
    assert m["result"] == "draw" and m["first_innings_declared"] == 1
    # first PSL final (Dubai, 2016): Islamabad United beat Quetta Gladiators by 6 wickets
    m = f.loc[959221]
    assert m["winner"] == "Islamabad United" and m["win_by_wickets"] == 6
