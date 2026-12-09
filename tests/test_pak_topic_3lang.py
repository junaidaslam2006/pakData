import pandas as pd

from pakdata import load_pak_topic_3lang

TOPICS = ["entertainment", "geography", "health", "politics", "science/technology",
          "sports", "travel"]
COLUMNS = ["sentence_id", "language", "split", "topic", "text"]


def test_shapes_and_types():
    b = load_pak_topic_3lang(as_frame=True)
    assert b.frame.shape == (3012, 5)
    assert list(b.frame.columns) == COLUMNS
    assert b.target.name == "topic"
    assert b.target_names == TOPICS
    assert list(b.data.columns) == b.feature_names == ["language", "text"]
    for col in ["language", "split", "topic"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(b.frame["sentence_id"])
    assert "License" in b.DESCR
    assert "CC BY-SA 4.0" in b.citation and "SIB-200" in b.citation and "FLORES" in b.citation


def test_no_leakage_columns_in_features():
    b = load_pak_topic_3lang(as_frame=True)
    for col in ["sentence_id", "split", "topic"]:
        assert col not in b.feature_names
    # another target is selectable
    b2 = load_pak_topic_3lang(target="language", as_frame=True)
    assert b2.target_names == ["pashto", "sindhi", "urdu"]
    assert "language" not in b2.feature_names


def test_return_X_y():
    X, y = load_pak_topic_3lang(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # text feature -> pandas under "auto"
    assert len(X) == len(y) == 3012
    X, y = load_pak_topic_3lang(return_X_y=True, as_frame=False)
    assert X.shape == (3012, 2) and y.shape == (3012,)


def test_values_plausible():
    df = load_pak_topic_3lang(as_frame=True).frame
    assert df.notna().all().all()
    assert not df.duplicated(["language", "sentence_id"]).any()
    assert set(df["topic"].astype(str)) == set(TOPICS)
    # official SIB-200 split sizes per language: 701 / 99 / 204 (1,004 sentences)
    ct = pd.crosstab(df["split"].astype(str), df["language"].astype(str))
    for lang in ["urdu", "pashto", "sindhi"]:
        assert ct.loc["train", lang] == 701
        assert ct.loc["dev", lang] == 99
        assert ct.loc["test", lang] == 204
    # the three languages hold the same 1,004 FLORES-200 sentence ids
    ids = df.groupby("language", observed=True)["sentence_id"].apply(frozenset)
    assert ids.nunique() == 1 and len(ids.iloc[0]) == 1004
    assert 0 <= df["sentence_id"].min() and df["sentence_id"].max() <= 2008
    # a sentence id has the same topic and split in every language
    per_id = df.groupby("sentence_id")[["topic", "split"]].nunique()
    assert (per_id == 1).all().all()
    # SIB-200's topic counts (same as its English annotation)
    counts = df[df["language"] == "urdu"]["topic"].value_counts()
    assert counts.to_dict() == {
        "science/technology": 252, "travel": 198, "politics": 146, "sports": 122,
        "health": 110, "entertainment": 93, "geography": 83,
    }
    # a verified row: FLORES sentence 431 (Turkey surrounded by seas) is geography/train
    r = df[(df["sentence_id"] == 431) & (df["language"] == "urdu")].iloc[0]
    assert r["topic"] == "geography" and r["split"] == "train"
    assert r["text"].startswith("ترکی کو تین اطراف سے سمندروں")
    # text is Perso-Arabic script and of sentence length
    assert df["text"].str.contains("[؀-ۿ]").all()
    assert df["text"].str.len().between(20, 400).all()
    # Sindhi-specific letters appear in Sindhi but not in Urdu
    sd = "[ڪڻڳڄ]"
    assert df.loc[df["language"] == "sindhi", "text"].str.contains(sd).mean() > 0.8
    assert df.loc[df["language"] == "urdu", "text"].str.contains(sd).mean() < 0.01
