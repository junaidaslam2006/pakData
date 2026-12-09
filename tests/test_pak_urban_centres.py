import numpy as np
import pandas as pd

from pakdata import load_pak_urban_centres

TARGET = "pop_growth_2000_2020_pct"
LEAKS = [
    "pop_2010", "pop_2015", "pop_2020", "pop_2025_proj", "pop_2030_proj",
    "built_up_2020_km2", "built_up_nonres_2020_km2", "building_height_avg_2020_m",
    "gdp_ppp_2020_musd", "pm25_emissions_2020_t", "nox_emissions_2020_t",
    "greenness_2020_ndvi", "flood_exposed_pop_share_100yr_2020_pct",
    "area_km2", "year_of_birth",
]


def test_shapes_and_types():
    b = load_pak_urban_centres(as_frame=True)
    assert b.frame.shape == (299, 34)
    assert b.target.name == TARGET
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == [TARGET]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Joint Research Centre" in b.citation
    assert b.version == "2026.12"
    for col in ["plausibility", "koppen_class", "river_basin"]:
        assert isinstance(b.frame[col].dtype, pd.CategoricalDtype)
    for col in ["pop_1975", "pop_2000", "pop_2020", "pop_2030_proj", "ucdb_id"]:
        assert pd.api.types.is_integer_dtype(b.frame[col])
    assert "province" not in b.frame.columns  # the UCDB has no province attribute


def test_no_leakage_columns_in_features():
    b = load_pak_urban_centres(as_frame=True)
    for col in LEAKS + ["ucdb_id", "name", TARGET]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 34 - 17 - 1
    # other targets can be chosen
    b2 = load_pak_urban_centres(target="pm25_emissions_2020_t", as_frame=True)
    assert b2.target.name == "pm25_emissions_2020_t"
    assert "pm25_emissions_2020_t" not in b2.feature_names


def test_return_X_y():
    X, y = load_pak_urban_centres(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 299
    X, y = load_pak_urban_centres(return_X_y=True, as_frame=False)
    assert X.shape == (299, 16) and y.shape == (299,)


def test_values_plausible():
    df = load_pak_urban_centres(as_frame=True).frame
    assert df["ucdb_id"].is_unique
    # only river_basin has gaps (11 centres, e.g. coastal Karachi, outside the WB basins)
    na = df.isna().sum()
    assert na[na > 0].to_dict() == {"river_basin": 11}
    # every centroid lies inside Pakistan's bounding box
    assert df["latitude"].between(23.5, 37.5).all() and df["longitude"].between(60.5, 78).all()
    # an urban centre has >= 50,000 inhabitants in the 2025 delineation epoch
    assert (df["pop_2025_proj"] >= 50_000).all()
    assert (df["built_up_nonres_2020_km2"] <= df["built_up_2020_km2"]).all()
    assert (df["built_up_2020_km2"] <= df["area_km2"]).all()
    assert df["flood_exposed_pop_share_100yr_2020_pct"].between(0, 100).all()
    assert df["year_of_birth"].between(1975, 2025).all()
    assert set(df["koppen_class"].astype(str)) == {"BWh", "BSh", "Cfa", "Cwa", "Csa", "BSk", "BWk"}
    # the derived target is the 2000 -> 2020 change of the two population columns
    g = 100 * (df["pop_2020"] / df["pop_2000"] - 1)
    assert np.allclose(g, df[TARGET], atol=0.01)  # target uses unrounded counts
    # totals verified against the source GeoPackage (GHS-UCDB R2024A V1-2)
    assert abs(df["pop_2020"].sum() - 105_003_546) < 10
    assert abs(df["pop_1975"].sum() - 31_532_947) < 10
    assert df["area_km2"].sum() == 11_552
    # exact values for the two largest centres
    k = df.set_index("name").loc["Karachi"]
    assert k["ucdb_id"] == 2457 and k["pop_2020"] == 18_736_014 and k["area_km2"] == 834
    assert abs(k["latitude"] - 24.8979) < 1e-3 and abs(k["longitude"] - 67.0657) < 1e-3
    assert k["koppen_class"] == "BWh"
    lh = df.set_index("name").loc["Lahore"]
    assert lh["ucdb_id"] == 7794 and lh["pop_2020"] == 13_470_554
    assert list(df.nlargest(3, "pop_2020")["name"]) == ["Karachi", "Lahore", "Faisalabad"]
