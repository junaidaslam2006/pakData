import numpy as np
import pandas as pd

from pakdata import load_pak_gender_indicators

TARGET = "female_labour_force_participation_pct"
LEAKS = ["female_to_male_lfp_ratio_pct", "female_share_of_labour_force_pct"]
COUNTRIES = {"AFG", "BGD", "BTN", "IND", "LKA", "MDV", "NPL", "PAK"}


def _pak(df, col, year):
    return df.loc[(df["country_iso3"] == "PAK") & (df["year"] == year), col].iloc[0]


def test_shapes_and_types():
    b = load_pak_gender_indicators(as_frame=True)
    assert b.frame.shape == (528, 39)
    assert b.target.name == TARGET
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == [TARGET]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "World Bank" in b.citation
    assert "ILO" in b.citation and "UNESCO" in b.citation
    df = b.frame
    assert isinstance(df["country_iso3"].dtype, pd.CategoricalDtype)
    assert isinstance(df["country"].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(df["year"])
    num = df.drop(columns=["country_iso3", "country", "year"])
    assert all(pd.api.types.is_float_dtype(num[c]) for c in num.columns)
    assert "province" not in df.columns


def test_no_leakage_columns_in_features():
    b = load_pak_gender_indicators(as_frame=True)
    for col in LEAKS + ["country", TARGET]:
        assert col not in b.feature_names
    assert "country_iso3" in b.feature_names and "year" in b.feature_names
    assert len(b.feature_names) == 39 - 4


def test_return_X_y():
    X, y = load_pak_gender_indicators(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # country_iso3 is categorical -> pandas under "auto"
    assert len(X) == len(y) == 528
    X, y = load_pak_gender_indicators(return_X_y=True, as_frame=False)
    assert X.shape == (528, 35) and y.shape == (528,)
    X, y = load_pak_gender_indicators(return_X_y=True, target="female_adult_literacy_pct")
    assert y.name == "female_adult_literacy_pct"


def test_panel_structure():
    df = load_pak_gender_indicators(as_frame=True).frame
    assert set(df["country_iso3"].astype(str)) == COUNTRIES
    assert not df.duplicated(["country_iso3", "year"]).any()
    assert (df.groupby("country_iso3", observed=True).size() == 66).all()
    assert df["year"].min() == 1960 and df["year"].max() == 2025
    names = dict(zip(df["country_iso3"].astype(str), df["country"].astype(str)))
    assert names["PAK"] == "Pakistan" and names["LKA"] == "Sri Lanka"
    # ILO labour series cover exactly 1990-2025 for every country
    has_t = df[df[TARGET].notna()]
    assert len(has_t) == 288 and has_t["year"].min() == 1990


def test_values_plausible():
    df = load_pak_gender_indicators(as_frame=True).frame
    pct = [c for c in df.columns if c.endswith("_pct") and "enrolment" not in c
           and "completion" not in c]
    for c in pct:
        v = df[c].dropna()
        assert ((v >= 0) & (v <= 100)).all(), c
    # the ratio column is the target over the male rate, as documented (the leakage)
    ratio = 100 * df[TARGET] / df["male_labour_force_participation_pct"]
    assert np.allclose(ratio.dropna(), df.loc[ratio.notna(), "female_to_male_lfp_ratio_pct"],
                       atol=1e-6)
    # women's participation is below men's in every country-year
    m = df[TARGET].notna()
    assert (df.loc[m, TARGET] < df.loc[m, "male_labour_force_participation_pct"]).all()


def test_exact_values_from_source():
    df = load_pak_gender_indicators(as_frame=True).frame
    # values checked against api.worldbank.org (source 14) on 2026-12-08
    assert abs(_pak(df, TARGET, 2024) - 23.989) < 1e-6
    assert abs(_pak(df, "male_labour_force_participation_pct", 2024) - 80.083) < 1e-6
    assert abs(_pak(df, "female_adult_literacy_pct", 2021) - 48.52) < 1e-3
    assert abs(_pak(df, "maternal_mortality_per_100k_live_births", 2023) - 155) < 1e-6
    assert abs(_pak(df, "women_married_by_18_pct_of_20_24", 2018) - 18.3) < 1e-6
    # Afghanistan has the lowest and Bhutan the highest female participation in the region
    by_c = df.groupby("country_iso3", observed=True)[TARGET].mean()
    assert by_c.idxmin() == "AFG" and by_c.idxmax() == "BTN"
    # documented source values: Taliban-era zero enrolment of girls
    afg = df[(df["country_iso3"] == "AFG") & (df["year"] == 2001)].iloc[0]
    assert afg["female_primary_enrolment_gross_pct"] == 0
    # Pakistan: women's literacy rose and still trails men's
    assert _pak(df, "female_adult_literacy_pct", 2021) > _pak(df, "female_adult_literacy_pct", 1981)
    assert _pak(df, "female_adult_literacy_pct", 2021) < _pak(df, "male_adult_literacy_pct", 2021)


def test_missing_values_are_kept():
    df = load_pak_gender_indicators(as_frame=True).frame
    # survey-based series are sparse; nothing was imputed
    assert df["women_married_by_18_pct_of_20_24"].notna().sum() == 32
    pk = df[df["country_iso3"] == "PAK"]
    assert set(pk.loc[pk["women_married_by_18_pct_of_20_24"].notna(), "year"]) == {1991, 2007, 2013, 2018}
    assert df[TARGET].isna().sum() == 528 - 288
