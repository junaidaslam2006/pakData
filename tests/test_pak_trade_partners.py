import numpy as np
import pandas as pd

import pakdata
from pakdata import load_pak_trade_partners

COLUMNS = [
    "year", "partner_iso3", "partner_name", "partner_region", "partner_subregion",
    "partner_income_group", "partner_is_former_country", "exports_usd", "imports_usd",
    "trade_balance_usd",
]
LEAKS = ["partner_iso3", "partner_name", "trade_balance_usd"]


def test_shapes_and_types():
    b = load_pak_trade_partners(as_frame=True)
    assert b.frame.shape == (10347, 10)
    assert list(b.frame.columns) == COLUMNS
    assert b.target.name == "exports_usd"
    assert b.target_names == ["exports_usd"]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "CC0" in b.citation and "Growth Lab" in b.citation
    for col in ["partner_region", "partner_subregion", "partner_income_group"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype)
    for col in ["year", "exports_usd", "imports_usd", "trade_balance_usd"]:
        assert pd.api.types.is_integer_dtype(b.frame[col])
    assert pd.api.types.is_bool_dtype(b.frame["partner_is_former_country"])


def test_no_leakage_columns_in_features():
    b = load_pak_trade_partners(as_frame=True)
    for col in LEAKS + ["exports_usd"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 10 - 4
    # with imports as target, exports stays a feature but the balance must still be excluded
    b2 = load_pak_trade_partners(target="imports_usd", as_frame=True)
    assert "trade_balance_usd" not in b2.feature_names and "exports_usd" in b2.feature_names


def test_return_X_y():
    X, y = load_pak_trade_partners(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 10347
    X, y = load_pak_trade_partners(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    assert len(pakdata.load("trade_partners").frame) == 10347


def test_values_plausible():
    df = load_pak_trade_partners(as_frame=True).frame
    assert not df.duplicated(["partner_iso3", "year"]).any()
    assert df["year"].min() == 1962 and df["year"].max() == 2024
    assert df["partner_iso3"].nunique() == 228 and "PAK" not in set(df["partner_iso3"])
    assert (df["partner_iso3"].str.len() == 3).all()  # "NAM" (Namibia) is not read as NaN
    assert (df[["exports_usd", "imports_usd"]] >= 0).all().all()
    assert ((df["exports_usd"] + df["imports_usd"]) > 0).all()  # absent pairs are not rows
    assert (df["trade_balance_usd"] == df["exports_usd"] - df["imports_usd"]).all()
    # only partner_income_group has gaps (20 territories without a WDI income group)
    na = df.isna().sum()
    assert na.drop("partner_income_group").sum() == 0
    assert df.loc[df["partner_income_group"].isna(), "partner_iso3"].nunique() == 20

    tot = df.groupby("year")[["exports_usd", "imports_usd"]].sum()
    # Pakistan's world totals in the Growth Lab's sitc_country_year.csv (USD)
    assert abs(tot.loc[2024, "exports_usd"] / 1e9 - 31.10) < 0.01
    assert abs(tot.loc[2024, "imports_usd"] / 1e9 - 57.68) < 0.01
    assert abs(tot.loc[2022, "imports_usd"] / 1e9 - 64.90) < 0.01
    assert (tot["imports_usd"] > tot["exports_usd"]).sum() > 50  # chronic deficit

    def row(iso, year):
        return df[(df["partner_iso3"] == iso) & (df["year"] == year)].iloc[0]

    # exact values checked against sitc_country_country_year.csv (Dataverse V18)
    assert row("USA", 2024)["exports_usd"] == 5_468_399_548
    assert row("CHN", 2024)["imports_usd"] == 18_628_941_466
    assert row("GBR", 1962)["exports_usd"] == 73_014_481
    # the USA is the largest export market and China the largest import source in 2024
    y24 = df[df["year"] == 2024].set_index("partner_iso3")
    assert y24["exports_usd"].idxmax() == "USA"
    assert y24["imports_usd"].idxmax() == "CHN"
    # Bangladesh appears as a partner only after independence (first year 1974 here)
    assert df.loc[df["partner_iso3"] == "BGD", "year"].min() >= 1972
    # trade with India collapsed after August 2019
    assert row("IND", 2020)["exports_usd"] < 0.05 * row("IND", 2018)["exports_usd"]
    assert np.isclose(df.groupby("year").size().loc[2024], 203)
