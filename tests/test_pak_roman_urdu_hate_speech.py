import pandas as pd

from pakdata import load_pak_roman_urdu_hate_speech

FINE = {"abusive_offensive", "normal", "religious_hate", "sexism", "profane_untargeted"}


def test_shapes_and_types():
    b = load_pak_roman_urdu_hate_speech(as_frame=True)
    assert b.frame.shape == (10_013, 4)
    assert list(b.frame.columns) == ["text", "label_coarse", "label_fine", "split"]
    assert b.target.name == "label_coarse"
    assert b.target_names == ["hate_offensive", "normal"]
    assert list(b.data.columns) == b.feature_names == ["text"]
    for col in ["label_coarse", "label_fine", "split"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_string_dtype(b.frame["text"]) or b.frame["text"].dtype == object
    assert "License" in b.DESCR and "Content warning" in b.DESCR
    assert "MIT" in b.citation and "M. Haroon Shakeel" in b.citation
    assert "Rizwan" in b.citation


def test_no_leakage_columns_in_features():
    for target in [None, "label_fine"]:
        b = load_pak_roman_urdu_hate_speech(target=target, as_frame=True)
        for col in ["label_coarse", "label_fine", "split"]:
            assert col not in b.feature_names
    b = load_pak_roman_urdu_hate_speech(target="label_fine", as_frame=True)
    assert b.target_names == sorted(FINE)


def test_return_X_y():
    X, y = load_pak_roman_urdu_hate_speech(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # text feature -> pandas under "auto"
    assert len(X) == len(y) == 10_013
    X, y = load_pak_roman_urdu_hate_speech(return_X_y=True, as_frame=False)
    assert X.shape == (10_013, 1) and y.shape == (10_013,)


def test_values_plausible():
    df = load_pak_roman_urdu_hate_speech(as_frame=True).frame
    assert df["text"].notna().all() and (df["text"].str.len() > 0).all()
    assert df[["label_coarse", "split"]].notna().all().all()
    # official split sizes = line counts of task_1_{train,validation,test}.tsv
    assert df["split"].value_counts().to_dict() == {"train": 7209, "test": 2003, "validation": 801}
    # coarse class counts per split, as in the task-1 files
    ct = pd.crosstab(df["split"], df["label_coarse"])
    assert ct.loc["train"].to_dict() == {"hate_offensive": 3358, "normal": 3851}
    assert ct.loc["validation"].to_dict() == {"hate_offensive": 373, "normal": 428}
    assert ct.loc["test"].to_dict() == {"hate_offensive": 933, "normal": 1070}
    # fine labels: 798 missing (documented), the rest consistent with the coarse label
    assert df["label_fine"].isna().sum() == 798
    missing = df.loc[df["label_fine"].isna(), "split"].astype(str).value_counts()
    assert missing.to_dict() == {"train": 574, "validation": 61, "test": 163}
    assert set(df["label_fine"].dropna().astype(str)) == FINE
    lab = df.dropna(subset=["label_fine"])
    assert ((lab["label_fine"].astype(str) == "normal")
            == (lab["label_coarse"].astype(str) == "normal")).all()
    assert df["label_fine"].value_counts()["religious_hate"] == 719
    assert df["label_fine"].value_counts()["sexism"] == 772
    # first train row and last test row of the source files, verified by hand
    assert df.iloc[0]["text"] == "pichwara se akhrot kahe fod rahe ho chicha"
    assert df.iloc[0]["label_coarse"] == "normal" and df.iloc[0]["split"] == "train"
    last = df.iloc[-1]
    assert last["split"] == "test" and last["label_fine"] == "profane_untargeted"
    # anonymisation: no raw URLs or handles left; 3 tweets carried a URL
    assert not df["text"].str.contains(r"https?://", regex=True).any()
    assert not df["text"].str.contains(r"(?<![\w@])@(?!USER\b)\w", regex=True).any()
    assert df["text"].str.contains("URL", regex=False).sum() == 3
    # text length bounds (characters)
    assert df["text"].str.len().between(5, 380).all()
