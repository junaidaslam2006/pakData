import pandas as pd

from pakdata import load_pak_films

N_ROWS, N_COLS = 733, 20
EXCLUDED = [
    "wikidata_qid", "wikidata_revision_id", "title", "title_ur", "release_date",
    "release_month", "original_languages", "genres", "directors", "countries_of_origin",
]


def test_shapes_and_types():
    b = load_pak_films(as_frame=True)
    assert b.frame.shape == (N_ROWS, N_COLS)
    assert b.target.name == "release_year"
    assert b.target_names == ["release_year"]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "CC0" in b.citation and "Wikidata" in b.citation
    f = b.frame
    assert isinstance(f["original_language"].dtype, pd.CategoricalDtype)
    assert isinstance(f["primary_genre"].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_datetime64_any_dtype(f["release_date"])
    for c in ["release_year", "duration_min", "n_genres", "n_directors", "n_cast_members",
              "n_original_languages", "n_countries_of_origin", "n_wikipedia_articles"]:
        assert pd.api.types.is_numeric_dtype(f[c]), c
    assert "province" not in f.columns


def test_no_leakage_columns_in_features():
    b = load_pak_films(as_frame=True)
    for col in EXCLUDED + ["release_year"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == N_COLS - len(EXCLUDED) - 1


def test_return_X_y_and_other_target():
    X, y = load_pak_films(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == N_ROWS
    X, y = load_pak_films(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0] == N_ROWS
    b = load_pak_films(target="original_language", as_frame=True)
    assert "original_language" not in b.feature_names
    assert "release_year" in b.feature_names
    assert {"Urdu", "Punjabi", "Bangla", "Sindhi", "Pashto"} <= set(b.target_names)


def test_values_plausible():
    df = load_pak_films(as_frame=True).frame
    assert df["wikidata_qid"].is_unique
    assert df["wikidata_qid"].str.fullmatch(r"Q\d+").all()
    assert df["title"].notna().all()
    assert df["countries_of_origin"].str.contains("Pakistan").all()
    # Pakistan's first feature film was released in 1948; snapshot ends in 2025
    assert df["release_year"].min() == 1948 and df["release_year"].max() == 2025
    assert df["release_year"].notna().sum() == 584
    # release_date, when present, lies in release_year
    d = df.dropna(subset=["release_date"])
    assert (d["release_date"].dt.year == d["release_year"]).all()
    assert (d["release_date"].dt.month == d["release_month"]).all()
    # language mix (snapshot 2026.12): Urdu and Punjabi dominate
    vc = df["original_language"].value_counts()
    assert vc["Urdu"] == 306 and vc["Punjabi"] == 180 and vc["Bangla"] == 26
    assert df["original_language"].isna().sum() == 179
    # Bangla-language Pakistani films are East Pakistan productions, so none after 1971
    assert df.loc[df["original_language"] == "Bangla", "release_year"].max() <= 1971
    # counts agree with the pipe-separated lists
    for lst, n in [("genres", "n_genres"), ("original_languages", "n_original_languages"),
                   ("directors", "n_directors"), ("countries_of_origin", "n_countries_of_origin")]:
        counted = df[lst].fillna("").map(lambda s: len(s.split(" | ")) if s else 0)
        assert (counted == df[n]).all(), lst
    g = df.dropna(subset=["genres"])
    assert df["primary_genre"].isna().sum() == df["genres"].isna().sum() == 357
    assert (g["primary_genre"].astype(str) == g["genres"].str.split(" | ", regex=False).str[0]).all()
    dur = df["duration_min"].dropna()
    assert len(dur) == 94 and dur.between(1, 300).all()


def test_known_films():
    df = load_pak_films(as_frame=True).frame.set_index("wikidata_qid")
    teri = df.loc["Q7702400"]  # Teri Yaad, first film released in Pakistan
    assert teri["title"] == "Teri Yaad"
    assert teri["release_date"] == pd.Timestamp("1948-08-07")
    assert teri["original_language"] == "Urdu" and teri["directors"] == "Daud Chand"
    mj = df.loc["Q3235102"]  # Maula Jatt (1979)
    assert mj["release_year"] == 1979 and mj["original_language"] == "Punjabi"
    assert mj["directors"] == "Yunus Malik" and mj["genres"] == "action film | crime film"
    lmj = df.loc["Q18358101"]  # The Legend of Maula Jatt (2022)
    assert lmj["release_date"] == pd.Timestamp("2022-10-13")
    assert lmj["duration_min"] == 153 and lmj["directors"] == "Bilal Lashari"
    joy = df.loc["Q112126298"]  # Joyland (2022): Urdu listed first, then Punjabi
    assert joy["original_languages"] == "Urdu | Punjabi" and joy["original_language"] == "Urdu"
