import numpy as np
import pandas as pd

from pakdata import load_pak_census_districts

PROVINCES = {
    "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad Capital Territory",
}


def test_shapes_and_types():
    b = load_pak_census_districts(as_frame=True)
    assert len(b.frame) == 136
    assert b.target.name == "literacy_rate_pct"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["literacy_rate_pct"]
    assert "License" in b.DESCR
    for leak in ("literacy_rate_male_pct", "literacy_rate_female_pct", "district", "district_code"):
        assert leak not in b.feature_names


def test_return_X_y():
    X, y = load_pak_census_districts(return_X_y=True)
    assert len(X) == len(y) == 136
    X2, y2 = load_pak_census_districts(return_X_y=True, as_frame=True)
    assert isinstance(X2, pd.DataFrame) and len(X2) == len(y2)


def test_growth_target():
    X, y = load_pak_census_districts(target="annual_growth_rate_pct", return_X_y=True, as_frame=True)
    assert "annual_growth_rate_pct" not in X.columns
    assert y.between(0, 15).all()


def test_totals_reconcile_with_pbs():
    df = load_pak_census_districts(as_frame=True).frame
    # PBS Census-2023 national total (4 provinces + ICT)
    assert df["population_2023"].sum() == 241_499_431
    by_prov = df.groupby("province", observed=True)["population_2023"].sum()
    assert by_prov["Punjab"] == 127_688_922
    assert (df["male"] + df["female"] + df["transgender"] == df["population_2023"]).all()
    assert (df["urban_population"] + df["rural_population"] == df["population_2023"]).all()


def test_values_plausible():
    df = load_pak_census_districts(as_frame=True).frame
    assert set(df["province"].astype(str)) == PROVINCES
    assert not df.duplicated(["province", "district"]).any()
    assert df["district_code"].is_unique
    for c in [c for c in df.columns if c.endswith("_pct") and c != "annual_growth_rate_pct"]:
        assert df[c].between(0, 100).all(), c
    assert np.allclose(df["urban_pct"], 100 * df["urban_population"] / df["population_2023"], atol=0.01)
    assert np.allclose(df["population_density_per_sq_km"],
                       df["population_2023"] / df["area_sq_km"].astype(float), rtol=1e-3)
    assert df["avg_household_size"].between(3, 12).all()
    assert df["sex_ratio_males_per_100_females"].between(90, 130).all()
    lahore = df.set_index("district").loc["Lahore"]
    assert lahore["population_2023"] == 13_004_135  # PBS Table 1
    assert abs(lahore["literacy_rate_pct"] - 79.62) < 0.01  # PBS Table 12
