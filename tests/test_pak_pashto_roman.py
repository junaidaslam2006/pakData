import pandas as pd

from pakdata import load_pak_pashto_roman

COLUMNS = ["pashto", "roman", "roman_rule", "n_chars", "is_multiword",
           "n_spellings_for_word", "script_letters"]


def test_shapes_and_types():
    b = load_pak_pashto_roman(as_frame=True)
    df = b.frame
    assert df.shape == (2685, 7)
    assert list(df.columns) == COLUMNS
    assert b.target.name == "roman"
    assert list(b.data.columns) == b.feature_names
    for c in ["pashto", "roman", "roman_rule"]:
        assert pd.api.types.is_string_dtype(df[c]) or pd.api.types.is_object_dtype(df[c])
    assert pd.api.types.is_integer_dtype(df["n_chars"])
    assert pd.api.types.is_integer_dtype(df["n_spellings_for_word"])
    assert pd.api.types.is_bool_dtype(df["is_multiword"])
    assert isinstance(df["script_letters"].dtype, pd.CategoricalDtype)
    assert "License" in b.DESCR and "not yet been proofread" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Ahmad, Junaid" in b.citation
    assert b.version == "2026.12"


def test_no_leakage_columns_in_features():
    b = load_pak_pashto_roman(as_frame=True)
    assert "roman" not in b.feature_names
    assert b.feature_names == [c for c in COLUMNS if c != "roman"]


def test_return_X_y():
    X, y = load_pak_pashto_roman(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # text features -> pandas under "auto"
    assert len(X) == len(y) == 2685
    X, y = load_pak_pashto_roman(return_X_y=True, target="pashto")
    assert y.name == "pashto" and "pashto" not in X.columns
    X, y = load_pak_pashto_roman(return_X_y=True, as_frame=False)
    assert X.shape == (2685, 6) and y.shape == (2685,)


def test_values_plausible():
    df = load_pak_pashto_roman(as_frame=True).frame
    assert df.notna().all().all()
    # each Roman spelling appears once (they are the keys of the source map)
    assert df["roman"].is_unique
    assert df["roman"].str.fullmatch(r"[a-z']+").all()
    assert df["pashto"].nunique() == 2174
    # n_spellings_for_word is the number of rows per Pashto word
    assert (df.groupby("pashto")["roman"].transform("size") == df["n_spellings_for_word"]).all()
    assert df["n_spellings_for_word"].between(1, 7).all()
    assert df["n_chars"].between(2, 11).all()
    assert (df["is_multiword"] == df["pashto"].str.contains(" ")).all()
    assert int(df["is_multiword"].sum()) == 41
    assert df["script_letters"].astype(str).value_counts().to_dict() == {
        "shared": 1420, "urdu": 664, "pashto": 594, "mixed": 7}
    # exact pairs from the source map
    pairs = set(zip(df["roman"], df["pashto"]))
    for pair in [("kha", "ښه"), ("der", "ډېر"), ("peshawar", "پېښور"), ("tsanga", "څنګه"),
                 ("zmong", "زموږ"), ("kyun", "کیوں")]:
        assert pair in pairs
    assert set(df.loc[df["pashto"] == "کوم", "roman"]) == {
        "kawam", "kawm", "kawom", "kawum", "kom", "koom", "kum"}
    assert set(df.loc[df["pashto"] == "څه", "roman"]) == {"sa", "tsa"}
    # roman_rule is the fixed table, e.g. ښ->kh, ږ->zh, څ->ts, final ه->a
    rule = dict(zip(df["pashto"], df["roman_rule"]))
    assert rule["ښه"] == "kha" and rule["زموږ"] == "zmozh" and rule["څومره"] == "tsomra"
    assert rule["پېښور"] == "pekhor"
    assert abs((df["roman_rule"] == df["roman"]).mean() - 0.225) < 0.005
    # dropped by the build: digits, single letters, "nan" (read as NaN by pandas)
    assert not df["pashto"].str.contains(r"[0-9٠-٩۰-۹]").any()
    assert not df["pashto"].isin(["ک", "ت", "ااا", "مم"]).any()
