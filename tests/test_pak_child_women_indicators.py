import numpy as np
import pandas as pd

from pakdata import load_pak_child_women_indicators

COLUMNS = [
    "indicator_code", "indicator", "theme", "estimate_type", "sex", "age_group",
    "wealth_quintile", "year", "time_period", "value", "lower_bound", "upper_bound",
    "unit", "obs_status", "data_source",
]
EXCLUDED = ["indicator", "time_period", "lower_bound", "upper_bound", "data_source"]
KEY = ["indicator_code", "sex", "age_group", "wealth_quintile", "time_period"]


def _frame():
    return load_pak_child_women_indicators(as_frame=True).frame


def _value(df, code, period, sex="Total", wealth="Total", age="Total"):
    row = df[(df["indicator_code"] == code) & (df["time_period"] == period)
             & (df["sex"] == sex) & (df["wealth_quintile"] == wealth) & (df["age_group"] == age)]
    assert len(row) == 1, (code, period, sex, wealth, age)
    return row["value"].iloc[0]


def test_shapes_and_types():
    b = load_pak_child_women_indicators(as_frame=True)
    assert b.frame.shape == (4131, 15)
    assert list(b.frame.columns) == COLUMNS
    assert b.target.name == "value"
    assert b.target_names == ["value"]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "CC BY 3.0 IGO" in b.license and "UN IGME" in b.citation
    for col in ["indicator_code", "theme", "estimate_type", "sex", "age_group",
                "wealth_quintile", "unit", "obs_status"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype), col
    assert pd.api.types.is_integer_dtype(b.frame["year"])
    for col in ["value", "lower_bound", "upper_bound"]:
        assert pd.api.types.is_float_dtype(b.frame[col])
    assert b.frame["indicator_code"].nunique() == 99
    assert "province" not in b.frame.columns  # national data only


def test_no_leakage_columns_in_features():
    b = load_pak_child_women_indicators(as_frame=True)
    for col in EXCLUDED + ["value"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 15 - len(EXCLUDED) - 1


def test_return_X_y_and_other_targets():
    X, y = load_pak_child_women_indicators(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 4131
    X, y = load_pak_child_women_indicators(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    b = load_pak_child_women_indicators(target="estimate_type", as_frame=True)
    assert b.target_names == ["administrative", "modelled", "survey"]


def test_keys_unique_and_categories():
    df = _frame()
    assert not df.duplicated(KEY).any()
    assert set(df["sex"].astype(str)) == {"Total", "Female", "Male"}
    assert set(df["estimate_type"].astype(str)) == {"modelled", "survey", "administrative"}
    assert set(df["wealth_quintile"].astype(str)) == {
        "Total", "Q1 (poorest)", "Q2", "Q3", "Q4", "Q5 (richest)"}
    # wealth quintiles exist only for under-five mortality and under-five deaths
    wq = df[df["wealth_quintile"] != "Total"]
    assert set(wq["indicator_code"].astype(str)) == {"CME_MRY0T4", "CME_TMY0T4"}
    assert (df["year"] == df["time_period"].str[:4].astype(int)).all()
    assert df["year"].between(1950, 2025).all()
    # 14 UNAIDS adolescent HIV cells are suppressed at the source and stay missing
    assert df["value"].isna().sum() == 14
    assert set(df.loc[df["value"].isna(), "indicator_code"].astype(str)) <= {
        "HVA_EPI_LHIV", "HVA_EPI_INF_ANN"}


def test_values_plausible():
    df = _frame()
    pct = df[df["unit"] == "%"]["value"].dropna()
    assert pct.between(0, 100).all()
    b = df.dropna(subset=["value", "lower_bound", "upper_bound"])
    assert (b["lower_bound"] <= b["value"] + 1e-6).all()
    assert (b["value"] <= b["upper_bound"] + 1e-6).all()
    # exact values checked against the UNICEF Data Warehouse on 2026-12-08
    assert abs(_value(df, "CME_MRY0T4", "1990") - 140.3932) < 1e-3  # U5MR per 1,000
    assert abs(_value(df, "CME_MRY0T4", "2024") - 55.9593) < 1e-3
    assert abs(_value(df, "MNCH_MMR", "2023") - 155.03) < 1e-6  # per 100,000 live births
    assert _value(df, "PT_F_20-24_MRD_U18_TND", "2018", age="20 to 24 years old") == 18.3  # child marriage, DHS 2017-18
    assert _value(df, "PT_F_20-24_MRD_U18_TND", "1993", age="20 to 24 years old") == 40.7
    assert _value(df, "IM_DTP3", "2024", age="12 to 23 months old") == 87
    # population in thousands: about 247.5 million in 2023 (UN WPP)
    assert 240_000 < _value(df, "DM_POP_TOT", "2023") < 255_000
    # under-five mortality fell every year since 1990 and is ordered NMR < IMR < U5MR
    u5 = df[(df["indicator_code"] == "CME_MRY0T4") & (df["sex"] == "Total")
            & (df["wealth_quintile"] == "Total") & (df["year"] >= 1990)].sort_values("year")
    assert (np.diff(u5["value"].to_numpy()) < 0).all()
    for y in ["1990", "2010", "2024"]:
        assert _value(df, "CME_MRM0", y) < _value(df, "CME_MRY0", y) < _value(df, "CME_MRY0T4", y)
    # boys die more often than girls in infancy, and the poorest quintile about twice as often
    # as the richest before age five
    assert _value(df, "CME_MRY0", "2024", sex="Male") > _value(df, "CME_MRY0", "2024", sex="Female")
    ratio = (_value(df, "CME_MRY0T4", "2024", wealth="Q1 (poorest)")
             / _value(df, "CME_MRY0T4", "2024", wealth="Q5 (richest)"))
    assert 1.5 < ratio < 2.5
