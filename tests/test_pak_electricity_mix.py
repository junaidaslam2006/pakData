import numpy as np
import pandas as pd

from pakdata import load_pak_electricity_mix

LEAKS = [
    "generation_yoy_change_twh",
    "generation_yoy_change_pct",
    "share_of_generation_pct",
    "share_of_generation_yoy_change_pp",
    "emissions_mtco2e",
    "emissions_yoy_change_mtco2e",
    "emissions_yoy_change_pct",
    "share_of_emissions_pct",
    "emissions_intensity_gco2e_per_kwh",
]
GENERATING = ["Bioenergy", "Coal", "Gas", "Hydro", "Nuclear", "Other fossil", "Solar", "Wind"]
AGGREGATES = {"Clean", "Demand", "Fossil", "Hydro, bioenergy and other renewables",
              "Renewables", "Total generation", "Wind and solar"}


def _frame():
    return load_pak_electricity_mix(as_frame=True).frame


def _pivot(df, col="generation_twh"):
    return df.pivot(index="year", columns="source", values=col)


def test_shapes_and_types():
    b = load_pak_electricity_mix(as_frame=True)
    assert b.frame.shape == (416, 14)
    assert b.target.name == "generation_twh"
    assert list(b.data.columns) == b.feature_names
    assert b.feature_names == ["year", "source", "is_aggregate", "capacity_gw"]
    assert b.target_names == ["generation_twh"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Ember" in b.citation
    df = b.frame
    assert isinstance(df["source"].dtype, pd.CategoricalDtype)
    assert df["is_aggregate"].dtype == bool
    assert pd.api.types.is_integer_dtype(df["year"])
    for c in df.columns.drop(["year", "source", "is_aggregate"]):
        assert pd.api.types.is_float_dtype(df[c]), c


def test_no_leakage_columns_in_features():
    b = load_pak_electricity_mix(as_frame=True)
    for col in LEAKS + ["generation_twh"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 14 - 1 - len(LEAKS)


def test_return_X_y_and_other_targets():
    X, y = load_pak_electricity_mix(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # source is categorical -> pandas under "auto"
    assert len(X) == len(y) == 416
    X, y = load_pak_electricity_mix(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    X, y = load_pak_electricity_mix(return_X_y=True, target="emissions_intensity_gco2e_per_kwh")
    assert y.name == "emissions_intensity_gco2e_per_kwh" and "generation_twh" in X.columns


def test_panel_complete_and_flags():
    df = _frame()
    assert not df.duplicated(["year", "source"]).any()
    assert sorted(df["year"].unique()) == list(range(2000, 2026))
    assert (df.groupby("year").size() == 16).all()
    agg = set(df.loc[df["is_aggregate"], "source"].astype(str))
    assert agg == AGGREGATES
    assert set(df.loc[~df["is_aggregate"], "source"].astype(str)) == set(GENERATING) | {"Net imports"}
    assert df["generation_twh"].notna().all()
    # missing values only where documented in the data card
    assert set(df.loc[df["capacity_gw"].isna(), "source"].astype(str)) == {"Demand", "Net imports"}
    assert set(df.loc[df["emissions_mtco2e"].isna(), "source"].astype(str)) == {"Demand"}


def test_values_plausible():
    df = _frame()
    g = _pivot(df)
    # Ember's aggregates are consistent with the individual sources
    assert np.allclose(g[GENERATING].sum(axis=1), g["Total generation"], atol=0.01)
    assert np.allclose(g["Total generation"] + g["Net imports"], g["Demand"], atol=0.01)
    assert np.allclose(g[["Coal", "Gas", "Other fossil"]].sum(axis=1), g["Fossil"], atol=0.01)
    assert np.allclose(g["Fossil"] + g["Clean"], g["Total generation"], atol=0.01)
    share = _pivot(df, "share_of_generation_pct")
    assert np.allclose(share[GENERATING].sum(axis=1), 100, atol=0.05)
    assert (g[GENERATING] >= 0).all().all()
    # total generation between 60 and 200 TWh a year over 2000-2025
    assert g["Total generation"].between(60, 200).all()
    # imported coal plants (Sahiwal, Port Qasim, ...) came online in 2017-2019
    assert (g.loc[2000:2016, "Coal"] < 1).all() and (g.loc[2017:, "Coal"] > 10).all()
    # the rooftop-solar boom: solar grows every year from 2019 and passes coal in 2025
    assert (g.loc[2019:, "Solar"].diff().dropna() > 0).all()
    assert g.loc[2025, "Solar"] > g.loc[2025, "Coal"]
    # fleet emissions intensity falls every year since 2017
    ei = _pivot(df, "emissions_intensity_gco2e_per_kwh")["Total generation"]
    assert (ei.loc[2017:].diff().dropna() < 0).all()


def test_exact_values_from_source():
    df = _frame().set_index(["year", "source"])
    tot24 = df.loc[(2024, "Total generation")]
    assert abs(tot24["generation_twh"] - 151.271) < 1e-6
    assert abs(tot24["emissions_mtco2e"] - 50.526) < 1e-6
    assert abs(tot24["emissions_intensity_gco2e_per_kwh"] - 334.01) < 1e-6
    assert abs(tot24["capacity_gw"] - 50.59) < 1e-6
    assert abs(df.loc[(2000, "Total generation"), "generation_twh"] - 66.49) < 1e-6
    assert abs(df.loc[(2025, "Solar"), "generation_twh"] - 36.222) < 1e-6
    assert abs(df.loc[(2025, "Solar"), "share_of_generation_pct"] - 21.225) < 1e-6
    assert abs(df.loc[(2025, "Demand"), "generation_twh"] - 170.97) < 1e-6
