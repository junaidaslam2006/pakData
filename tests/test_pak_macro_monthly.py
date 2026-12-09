import numpy as np
import pandas as pd

from pakdata import load_pak_macro_monthly

LEAKS = ["month", "cpi_index", "cpi_sa_index", "core_cpi_index"]


def _frame():
    return load_pak_macro_monthly(as_frame=True).frame


def test_shapes_and_types():
    b = load_pak_macro_monthly(as_frame=True)
    assert b.frame.shape == (440, 23)
    assert b.target.name == "cpi_inflation_yoy_sa_pct"
    assert b.target_names == ["cpi_inflation_yoy_sa_pct"]
    assert list(b.data.columns) == b.feature_names
    assert pd.api.types.is_datetime64_any_dtype(b.frame["month"])
    for c in b.frame.columns.drop("month"):
        assert pd.api.types.is_numeric_dtype(b.frame[c]), c
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Global Economic Monitor" in b.citation
    assert b.version == "2026.12"


def test_no_leakage_columns_in_features():
    b = load_pak_macro_monthly(as_frame=True)
    for col in LEAKS + ["cpi_inflation_yoy_sa_pct"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 23 - len(LEAKS) - 1


def test_return_X_y():
    X, y = load_pak_macro_monthly(return_X_y=True)
    assert isinstance(X, np.ndarray)  # all features numeric -> numpy under "auto"
    assert X.shape == (440, 18) and y.shape == (440,)
    X, y = load_pak_macro_monthly(return_X_y=True, as_frame=True, target="pkr_per_usd")
    assert y.name == "pkr_per_usd" and "pkr_per_usd" not in X.columns
    assert y.notna().all()


def test_calendar_is_complete_and_monthly():
    df = _frame()
    months = df["month"]
    assert months.is_unique and months.is_monotonic_increasing
    assert months.iloc[0] == pd.Timestamp("1990-01-01")
    assert months.iloc[-1] == pd.Timestamp("2026-08-01")
    assert (months.dt.day == 1).all()
    assert len(pd.date_range(months.iloc[0], months.iloc[-1], freq="MS")) == len(df)
    assert (df["year"] == months.dt.year).all()
    assert (df["month_of_year"] == months.dt.month).all()


def test_values_match_source():
    df = _frame().set_index("month")
    # exact values from the World Bank API (GEM, lastupdated 2026-12-03), rounded to 6 dp
    assert df.loc["2026-08-01", "pkr_per_usd"] == 277.736481
    assert df.loc["2023-01-01", "pkr_per_usd"] == 233.380568
    assert df.loc["2023-01-01", "total_reserves_musd"] == 7910.01
    assert df.loc["2023-05-01", "cpi_inflation_yoy_sa_pct"] == 38.297362
    assert df.loc["2026-07-01", "cpi_inflation_yoy_sa_pct"] == 9.239951
    assert df.loc["1990-01-01", "exports_musd"] == 482.9
    # inflation peaked in May 2023 (PBS headline: 38.0%)
    assert df["cpi_inflation_yoy_sa_pct"].idxmax() == pd.Timestamp("2023-05-01")
    # target is the 12-month change of the seasonally adjusted CPI (why the CPI levels are excluded)
    yoy = (df["cpi_sa_index"] / df["cpi_sa_index"].shift(12) - 1) * 100
    assert (yoy - df["cpi_inflation_yoy_sa_pct"]).abs().max() < 1e-4
    # effective exchange rates are 2010 = 100
    assert abs(df.loc["2010", "neer_index_2010_100"].mean() - 100) < 0.01
    assert abs(df.loc["2010", "reer_index_2010_100"].mean() - 100) < 0.01


def test_values_plausible():
    df = _frame()
    assert df["pkr_per_usd"].notna().all()
    assert df["pkr_per_usd"].between(20, 310).all()
    # the rupee lost value against the dollar over the period
    assert df["pkr_per_usd"].iloc[-1] > 10 * df["pkr_per_usd"].iloc[0]
    assert df["cpi_inflation_yoy_sa_pct"].dropna().between(-5, 45).all()
    for c in ["exports_musd", "imports_musd", "total_reserves_musd",
              "reserves_import_cover_months", "industrial_production_const_usd"]:
        assert (df[c].dropna() > 0).all(), c
    # calendar-year merchandise exports were about US$29-33 billion in 2023-2024
    annual = df.groupby("year")["exports_musd"].sum()
    assert 25_000 < annual[2023] < 35_000 and 25_000 < annual[2024] < 35_000
    # Pakistan runs a merchandise trade deficit in every recent year
    trade = df[df["year"].between(2010, 2025)].groupby("year")[["exports_musd", "imports_musd"]].sum()
    assert (trade["imports_musd"] > trade["exports_musd"]).all()


def test_documented_coverage_gaps():
    df = _frame().set_index("month")
    na = df.isna().sum()
    assert na["pkr_per_usd"] == 0
    assert na["cpi_inflation_yoy_sa_pct"] == 1  # 2026-08 not yet published
    assert na["stock_market_index_pkr"] == 201  # starts 2006-09 (200) + gap at 2007-09 (1)
    assert na["core_cpi_index"] == 269  # 2006-04 .. 2020-06 only
    assert df["neer_index_2010_100"].last_valid_index() == pd.Timestamp("2024-10-01")
    assert df["imports_const_musd"].last_valid_index() == pd.Timestamp("2016-01-01")
