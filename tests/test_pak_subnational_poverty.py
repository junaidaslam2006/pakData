import numpy as np
import pandas as pd

from pakdata import load_pak_subnational_poverty

TARGET = "poverty_headcount_420usd_share"
LEAKS = ["poverty_headcount_300usd_share", "poverty_headcount_830usd_share", "prosperity_gap_28usd"]
REGIONS = {"Balochistan", "Sindh", "Khyber Pakhtunkhwa", "Punjab and Islamabad Capital Territory"}
YEARS = [2001, 2004, 2005, 2007, 2010, 2011, 2013, 2015, 2018, 2024]
COLUMNS = [
    "region", "region_label", "spid_geo_code", "survey", "survey_year", "reference_year",
    "group_type", "group", "mean_consumption_usd_ppp2021_day",
    "poverty_headcount_300usd_share", "poverty_headcount_420usd_share",
    "poverty_headcount_830usd_share", "prosperity_gap_28usd", "gini_index", "theil_index",
]


def frame():
    return load_pak_subnational_poverty(as_frame=True).frame


def test_shapes_and_types():
    b = load_pak_subnational_poverty(as_frame=True)
    assert b.frame.shape == (280, 15)
    assert list(b.frame.columns) == COLUMNS
    assert b.target.name == TARGET
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == [TARGET]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "World Bank" in b.citation
    for c in ["region", "survey", "group_type", "group"]:
        assert isinstance(b.frame[c].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(b.frame["survey_year"])
    for c in COLUMNS[8:]:
        assert pd.api.types.is_float_dtype(b.frame[c])
    # merged units: the column must not pretend to be the official province list
    assert "province" not in b.frame.columns


def test_no_leakage_columns_in_features():
    b = load_pak_subnational_poverty(as_frame=True)
    for col in LEAKS + ["region_label", "spid_geo_code", TARGET]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 15 - 6
    b2 = load_pak_subnational_poverty(target="gini_index", as_frame=True)
    assert b2.target_column == "gini_index" and "gini_index" not in b2.feature_names


def test_return_X_y():
    X, y = load_pak_subnational_poverty(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 280
    X, y = load_pak_subnational_poverty(return_X_y=True, as_frame=False)
    assert X.shape == (280, 9) and y.shape == (280,)


def test_structure_complete():
    df = frame()
    assert df.notna().all().all()
    assert set(df["region"].astype(str)) == REGIONS
    assert sorted(df["survey_year"].unique()) == YEARS
    assert set(df["group"].astype(str)) == {"all", "female", "male", "0-5", "6-11", "12-17", "17+"}
    assert not df.duplicated(["region", "survey_year", "group"]).any()
    assert (df.groupby(["region", "survey_year"], observed=True).size() == 7).all()
    assert set(df.loc[df["survey"] == "PIHS", "survey_year"]) == {2001}
    assert df.loc[df["region"] == "Khyber Pakhtunkhwa", "region_label"].unique().tolist() == [
        "North-West Frontier & Federally Administered Tribal Areas"]
    assert df.loc[df["region"] == "Punjab and Islamabad Capital Territory",
                  "region_label"].unique().tolist() == ["Punjab & Islamabad"]


def test_values_plausible():
    df = frame()
    shares = ["poverty_headcount_300usd_share", TARGET, "poverty_headcount_830usd_share"]
    assert ((df[shares] > 0) & (df[shares] < 1)).all().all()
    # higher lines catch more people
    assert (df["poverty_headcount_300usd_share"] <= df[TARGET]).all()
    assert (df[TARGET] <= df["poverty_headcount_830usd_share"]).all()
    assert df["mean_consumption_usd_ppp2021_day"].between(2, 7).all()  # $/day, not monthly
    assert df["gini_index"].between(0.15, 0.4).all()  # fractions, not 0-100
    assert (df["prosperity_gap_28usd"] > 1).all() and (df["theil_index"] > 0).all()
    # the "all" row is a weighted mix of the female and male rows
    p = df.pivot_table(index=["region", "survey_year"], columns="group", values=TARGET,
                       observed=True)
    lo, hi = p[["female", "male"]].min(axis=1), p[["female", "male"]].max(axis=1)
    assert ((p["all"] >= lo - 1e-9) & (p["all"] <= hi + 1e-9)).all()
    # young children are poorer than adults everywhere
    assert (p["0-5"] > p["17+"]).all()


def test_exact_values_from_source():
    df = frame()
    a = df[df["group"] == "all"].set_index(["region", "survey_year"])
    # values checked against the World Bank SPID AM26 workbook
    assert np.isclose(a.loc[("Balochistan", 2018), TARGET], 0.737889, atol=1e-6)
    assert np.isclose(a.loc[("Sindh", 2018), "mean_consumption_usd_ppp2021_day"], 5.411033, atol=1e-6)
    assert np.isclose(a.loc[("Punjab and Islamabad Capital Territory", 2018), "gini_index"],
                      0.294482, atol=1e-6)
    assert np.isclose(a.loc[("Sindh", 2024), TARGET], 0.503139, atol=1e-6)
    assert np.isclose(a.loc[("Balochistan", 2024), TARGET], 0.695087, atol=1e-6)
    assert np.isclose(a.loc[("Balochistan", 2024), "reference_year"], 2024.6)
    # Balochistan is the poorest region in every survey since 2005;
    # Punjab and Islamabad the least poor in every survey except 2004 (Sindh)
    t = a[TARGET].unstack("region")
    assert (t.loc[2005:].idxmax(axis=1) == "Balochistan").all()
    assert (t.drop(index=2004).idxmin(axis=1) == "Punjab and Islamabad Capital Territory").all()
    # poverty fell sharply between 2001 and 2018 in every region
    assert (t.loc[2018] < t.loc[2001] - 0.1).all()
