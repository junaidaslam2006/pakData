import numpy as np
import pandas as pd
from pakdata import load_pak_economy


def test_shapes_and_types():
    b = load_pak_economy(as_frame=True)
    assert len(b.frame) >= 66
    assert b.target.name == "gdp_growth_pct"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["gdp_growth_pct"]
    assert "License" in b.DESCR and "CC BY 4.0" in b.DESCR
    assert b.license == "CC BY 4.0"


def test_return_X_y_numpy_when_possible():
    X, y = load_pak_economy(return_X_y=True, as_frame=False)
    assert isinstance(X, np.ndarray)
    assert len(X) == len(y)


def test_leakage_columns_excluded():
    b = load_pak_economy(as_frame=True)
    for c in ("gdp_constant_2015_usd", "gdp_per_capita_growth_pct", "gdp_current_usd"):
        assert c in b.frame.columns
        assert c not in b.feature_names
    assert "year" in b.feature_names


def test_years_unique_sorted_contiguous():
    df = load_pak_economy(as_frame=True).frame
    years = df["year"].to_numpy()
    assert years[0] == 1960
    assert (np.diff(years) == 1).all()


def test_values_plausible():
    df = load_pak_economy(as_frame=True).frame
    g = df["gdp_growth_pct"].dropna()
    assert len(g) >= 60 and g.between(-15, 20).all()
    assert df["exchange_rate_pkr_per_usd"].dropna().gt(0).all()
    assert df["population_total"].dropna().between(3e7, 4e8).all()
    for c in [c for c in df.columns if c.endswith("_pct_population") or c.startswith("urban_")]:
        assert df[c].dropna().between(0, 100).all(), c
    assert df["life_expectancy_years"].dropna().between(30, 90).all()
    # real growth recomputed from constant-price GDP matches the published rate
    recomputed = df["gdp_constant_2015_usd"].pct_change() * 100
    diff = (recomputed - df["gdp_growth_pct"]).abs().dropna()
    assert diff.max() < 0.05


def test_other_targets():
    X, y = load_pak_economy(target="inflation_cpi_pct", return_X_y=True, as_frame=True)
    assert y.name == "inflation_cpi_pct" and "inflation_cpi_pct" not in X.columns


def test_documented_source_breaks_present():
    """Ties the data-card caveats to the data: WDI's 2000 base-year splice and the
    2012 break in the ILO unemployment series."""
    b = load_pak_economy(as_frame=True)
    df = b.frame.set_index("year")
    assert abs(df.loc[2000, "gdp_deflator_inflation_pct"] - 68.01) < 0.1
    assert df.loc[2000, "gdp_current_usd"] / df.loc[1999, "gdp_current_usd"] > 1.4
    assert df.loc[2000, "broad_money_pct_gdp"] < df.loc[1999, "broad_money_pct_gdp"] - 10
    u = df["unemployment_pct_labour_force"]
    assert u.loc[1991:2011].max() < 1.0 and u.loc[2012] > 3.0
    assert "Structural break in 2000" in b.DESCR and "Unemployment break in 2012" in b.DESCR


def test_target_nan_only_1960():
    X, y = load_pak_economy(return_X_y=True, as_frame=True)
    df = load_pak_economy(as_frame=True).frame
    assert y.isna().sum() == 1
    assert df.loc[y.isna(), "year"].tolist() == [1960]
