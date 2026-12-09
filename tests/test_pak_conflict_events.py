import pandas as pd

from pakdata import load_pak_conflict_events

DEATH_PARTS = ["deaths_side_a", "deaths_side_b", "deaths_civilians", "deaths_unknown"]
LEAKS = DEATH_PARTS + ["deaths_low", "deaths_high"]
IDS = ["event_id", "date_start", "date_end", "conflict_name", "dyad_name", "adm_2_ucdp"]


def test_shapes_and_types():
    b = load_pak_conflict_events(as_frame=True)
    assert b.frame.shape == (9025, 26)
    assert b.target.name == "deaths_best"
    assert b.target_names == ["deaths_best"]
    assert list(b.data.columns) == b.feature_names
    assert len(b.feature_names) == 26 - 13
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Sundberg" in b.citation and "Davies" in b.citation
    f = b.frame
    for col in ["type_of_violence", "side_a", "side_b", "province", "adm_1_ucdp"]:
        assert isinstance(f[col].dtype, pd.CategoricalDtype), col
    for col in ["date_start", "date_end"]:
        assert pd.api.types.is_datetime64_any_dtype(f[col])
    for col in LEAKS + ["deaths_best", "year", "month", "where_prec", "date_prec"]:
        assert pd.api.types.is_integer_dtype(f[col]), col
    # free text from news reports is not redistributed
    for col in ["source_article", "source_headline", "source_original", "where_description"]:
        assert col not in f.columns


def test_no_leakage_columns_in_features():
    b = load_pak_conflict_events(as_frame=True)
    for col in LEAKS + IDS + ["deaths_best"]:
        assert col not in b.feature_names


def test_return_X_y():
    X, y = load_pak_conflict_events(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 9025
    X, y = load_pak_conflict_events(return_X_y=True, as_frame=False)
    assert X.shape == (9025, 13) and y.shape == (9025,)
    b = load_pak_conflict_events(target="type_of_violence", as_frame=True)
    assert b.target_names == ["non-state", "one-sided", "state-based"]


def test_values_plausible():
    f = load_pak_conflict_events(as_frame=True).frame
    assert f["event_id"].is_unique
    assert f["province"].notna().all()
    # only these two columns have missing values (documented in the card)
    na = f.isna().sum()
    assert na[na > 0].to_dict() == {"adm_2_ucdp": 167, "number_of_sources": 4302}
    assert f["year"].between(1989, 2025).all()
    assert (f["date_end"] >= f["date_start"]).all()
    assert f["latitude"].between(23.5, 37.2).all() and f["longitude"].between(60.5, 77.9).all()
    # the four components always sum to the best estimate
    assert (f[DEATH_PARTS].sum(axis=1) == f["deaths_best"]).all()
    # event_clarity counts after the 52 province-less events are dropped (card says 117)
    assert f["event_clarity"].value_counts().to_dict() == {1: 8908, 2: 117}
    assert (f[LEAKS + ["deaths_best"]] >= 0).all().all()
    # totals of the kept events, as printed by the build script
    assert f["deaths_best"].sum() == 48_264
    assert f["deaths_low"].sum() == 46_983 and f["deaths_high"].sum() == 57_594
    by_type = f.groupby("type_of_violence", observed=True)["deaths_best"].sum().to_dict()
    assert by_type == {"non-state": 4145, "one-sided": 5051, "state-based": 39068}
    # one-sided violence is exactly the violence against civilians
    assert ((f["type_of_violence"] == "one-sided") == (f["side_b"] == "Civilians")).all()
    # province counts; FATA events are mapped to Khyber Pakhtunkhwa
    counts = f["province"].value_counts().to_dict()
    assert counts["Khyber Pakhtunkhwa"] == 6315 and counts["Balochistan"] == 1680
    assert counts["Gilgit-Baltistan"] == 13 and counts["Islamabad Capital Territory"] == 17
    fata = f[f["adm_1_ucdp"] == "Federally Administered Tribal Areas"]
    assert len(fata) == 3520 and (fata["province"] == "Khyber Pakhtunkhwa").all()
    # violence peaked in 2009-2010 (2010 is highest once the 2009 country-wide aggregate is dropped)
    per_year = f.groupby("year")["deaths_best"].sum()
    assert per_year.idxmax() == 2010 and per_year[2010] == 6523 and per_year[2009] == 6086


def test_known_events():
    f = load_pak_conflict_events(as_frame=True).frame.set_index("event_id")
    # 16 Dec 2014 attack on the Army Public School, Peshawar
    aps = f.loc[156098]
    assert str(aps["date_start"].date()) == "2014-12-16"
    assert aps["side_a"] == "TTP" and aps["type_of_violence"] == "one-sided"
    assert aps["province"] == "Khyber Pakhtunkhwa" and aps["adm_2_ucdp"] == "Peshawar district"
    assert aps["deaths_civilians"] == aps["deaths_best"] == 146
    # 13 Jul 2018 Mastung election-rally bombing, the deadliest single event kept
    mastung = f.loc[274819]
    assert str(mastung["date_start"].date()) == "2018-07-13"
    assert mastung["side_a"] == "IS" and mastung["province"] == "Balochistan"
    assert mastung["deaths_best"] == 149 == f["deaths_best"].max()
    # 30 Jan 2023 Peshawar Police Lines mosque bombing
    assert f.loc[462486, "deaths_best"] == 102
    assert f.loc[462486, "dyad_name"] == "Government of Pakistan - TTP"
