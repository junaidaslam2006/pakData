import numpy as np
import pandas as pd

from pakdata import load_pak_food_prices

COLUMNS = [
    "date", "year", "month", "province", "city", "latitude_deg", "longitude_deg",
    "category", "commodity", "unit", "price_pkr", "price_usd",
]


def _price(df, city, commodity, date):
    r = df[(df["city"] == city) & (df["commodity"] == commodity) & (df["date"] == date)]
    assert len(r) == 1
    return float(r["price_pkr"].iloc[0])


def test_shapes_and_types():
    b = load_pak_food_prices(as_frame=True)
    assert b.frame.shape == (14430, 12)
    assert list(b.frame.columns) == COLUMNS
    assert b.target.name == "price_pkr"
    assert b.target_names == ["price_pkr"]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "CC BY-IGO" in b.citation and "World Food Programme" in b.citation
    assert pd.api.types.is_datetime64_any_dtype(b.frame["date"])
    for c in ["province", "city", "category", "commodity", "unit"]:
        assert isinstance(b.frame[c].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_float_dtype(b.frame["price_pkr"])


def test_no_leakage_columns_in_features():
    b = load_pak_food_prices(as_frame=True)
    for col in ["date", "price_usd", "price_pkr"]:
        assert col not in b.feature_names
    assert b.feature_names == [
        "year", "month", "province", "city", "latitude_deg", "longitude_deg",
        "category", "commodity", "unit",
    ]
    b2 = load_pak_food_prices(target="price_usd", as_frame=True)
    assert b2.target.name == "price_usd" and "price_pkr" in b2.feature_names


def test_return_X_y():
    X, y = load_pak_food_prices(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 14430
    X, y = load_pak_food_prices(return_X_y=True, as_frame=False)
    assert X.shape == (14430, 9) and y.shape == (14430,)


def test_values_plausible():
    df = load_pak_food_prices(as_frame=True).frame
    assert df.notna().all().all()
    assert not df.duplicated(["date", "city", "commodity", "unit"]).any()
    assert df["date"].min() == pd.Timestamp("2004-01-15")
    assert df["date"].max() == pd.Timestamp("2026-10-15")
    assert (df["date"].dt.day == 15).all()
    assert set(df["city"].astype(str)) == {"Karachi", "Lahore", "Multan", "Peshawar", "Quetta"}
    assert dict(zip(df["city"].astype(str), df["province"].astype(str))) == {
        "Karachi": "Sindh", "Lahore": "Punjab", "Multan": "Punjab",
        "Peshawar": "Khyber Pakhtunkhwa", "Quetta": "Balochistan",
    }
    assert df["commodity"].nunique() == 18
    assert (df["price_pkr"] > 0).all()
    # wheat flour and basmati rice are complete monthly series: 274 months x 5 cities
    for c in ["Wheat flour", "Rice (basmati, broken)"]:
        assert (df[df["commodity"] == c].groupby("city", observed=True).size() == 274).all()
    # exact values checked against WFP's CSV (retrieved 2026-12-08)
    assert _price(df, "Quetta", "Wheat flour", "2004-01-15") == 13
    assert _price(df, "Lahore", "Wheat flour", "2026-10-15") == 116
    assert _price(df, "Karachi", "Wage (non-qualified labour, non-agricultural)", "2026-10-15") == 1478
    # implied PKR per USD tracks the rupee: about 60 in 2004, about 280 since 2023
    rate = (df["price_pkr"] / df["price_usd"]).groupby(df["year"]).median()
    assert 50 < rate[2004] < 70 and (rate.loc[2023:].between(250, 310)).all()
    # the 2023 wheat flour price spike: mean price more than 9x its 2004 level
    wf = df[df["commodity"] == "Wheat flour"].groupby("year")["price_pkr"].mean()
    assert wf[2023] > 9 * wf[2004] and wf.idxmax() == 2023
    # units are fixed per commodity
    assert (df.groupby("commodity", observed=True)["unit"].nunique() == 1).all()
