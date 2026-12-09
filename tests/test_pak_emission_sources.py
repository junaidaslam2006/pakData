import numpy as np
import pandas as pd

from pakdata import load_pak_emission_sources

LEAKS = [
    "emissions_factor",
    "emissions_factor_units",
    "emissions_co2_t",
    "emissions_ch4_t",
    "emissions_n2o_t",
]
OFFICIAL = {
    "Azad Jammu and Kashmir", "Balochistan", "Gilgit-Baltistan", "Islamabad Capital Territory",
    "Khyber Pakhtunkhwa", "Punjab", "Sindh",
}


def test_shapes_and_types():
    b = load_pak_emission_sources(as_frame=True)
    assert b.frame.shape == (15065, 21)
    assert b.target.name == "emissions_co2e_100yr_t"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["emissions_co2e_100yr_t"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Climate TRACE" in b.citation
    for col in ["province", "sector", "subsector", "source_type", "asset_type",
                "activity_units", "capacity_units"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype), col
    for col in ["latitude", "longitude", "activity", "capacity", "capacity_factor",
                "emissions_co2e_100yr_t", "emissions_co2_t"]:
        assert pd.api.types.is_float_dtype(b.frame[col]), col
    assert pd.api.types.is_integer_dtype(b.frame["year"])
    assert pd.api.types.is_integer_dtype(b.frame["source_id"])


def test_no_leakage_columns_in_features():
    b = load_pak_emission_sources(as_frame=True)
    for col in LEAKS + ["source_id", "source_name", "emissions_co2e_100yr_t"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 21 - 8


def test_return_X_y():
    X, y = load_pak_emission_sources(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 15065
    X, y = load_pak_emission_sources(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    b = load_pak_emission_sources(target="sector", as_frame=True)
    assert "sector" not in b.feature_names and len(b.target_names) == 9


def test_values_plausible():
    df = load_pak_emission_sources(as_frame=True).frame
    assert not df.duplicated(["source_id", "year"]).any()
    assert sorted(df["year"].unique()) == [2021, 2022, 2023, 2024, 2025]
    assert (df.groupby("year").size() == 3013).all()
    assert df["province"].notna().all() and set(df["province"].astype(str)) == OFFICIAL
    assert set(df["source_type"].astype(str)) == {"point-source", "gadm-aggregation"}
    # inside Pakistan's bounding box
    assert df["latitude"].between(23.5, 37.5).all() and df["longitude"].between(60.5, 77.5).all()
    # only the documented missing values
    na = df.isna().sum()
    assert set(na[na > 0].index) == {"asset_type", "activity", "activity_units", "capacity",
                                     "capacity_units", "capacity_factor", "emissions_factor",
                                     "emissions_factor_units"}
    assert na["asset_type"] == 2825 and na["activity"] == 20
    # yearly totals over all sources, as returned by the API (t CO2e, 100-yr GWP)
    tot = df.groupby("year")["emissions_co2e_100yr_t"].sum()
    assert abs(tot[2023] - 240_274_008) < 1_000
    assert abs(tot[2025] - 258_824_838) < 1_000
    # exact values checked against api.climatetrace.org
    thar = df[(df["source_id"] == 6569) & (df["year"] == 2023)].iloc[0]
    assert thar["source_name"] == "Thar Block I power station" and thar["province"] == "Sindh"
    assert thar["emissions_co2e_100yr_t"] == 4_895_300 and thar["capacity"] == 1320
    assert thar["capacity_units"] == "MW" and thar["asset_type"] == "coal"
    lhr = df[(df["source_name"] == "Lahore Division") & (df["subsector"] == "road-transportation")]
    assert abs(lhr.set_index("year").loc[2025, "emissions_co2e_100yr_t"] - 6_789_444.292) < 0.01
    # net sinks are negative, emitters are not
    sinks = {"net-forest-land", "net-shrubgrass", "net-wetland", "removals"}
    neg = df[df["emissions_co2e_100yr_t"] < 0]
    assert set(neg["subsector"].astype(str)) <= sinks
    # target = activity x emissions factor where both are published
    m = df["activity"].notna() & df["emissions_factor"].notna() & (df["activity"] > 0)
    ok = np.isclose(df.loc[m, "activity"] * df.loc[m, "emissions_factor"],
                    df.loc[m, "emissions_co2e_100yr_t"], rtol=1e-3, atol=1)
    assert ok.mean() > 0.95
    # Punjab and Sindh dominate emissions; power is the largest sector in 2023
    d23 = df[df["year"] == 2023]
    by_prov = d23.groupby("province", observed=True)["emissions_co2e_100yr_t"].sum()
    assert by_prov.idxmax() == "Punjab" and by_prov["Sindh"] > by_prov["Balochistan"]
    assert d23.groupby("sector", observed=True)["emissions_co2e_100yr_t"].sum().idxmax() == "power"
