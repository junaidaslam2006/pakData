import numpy as np
import pandas as pd

from pakdata import load_pak_population_projections

TARGET = "tfr_births_per_woman"
LEAKS = [
    "nrr_daughters_per_woman", "births_thousands", "births_mothers_15_19_thousands",
    "crude_birth_rate_per_1000", "natural_change_thousands", "natural_change_rate_per_1000",
    "population_change_thousands", "population_growth_rate_pct", "doubling_time_years",
    "births_surviving_age1_thousands", "infant_deaths_thousands", "under5_deaths_thousands",
    "population_jan1_thousands",
]


def test_shapes_and_types():
    b = load_pak_population_projections(as_frame=True)
    assert b.frame.shape == (151, 56)
    assert b.target.name == TARGET
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == [TARGET]
    assert "License" in b.DESCR
    assert "CC BY 3.0 IGO" in b.citation and "Population Division" in b.citation
    df = b.frame
    assert df["is_projection"].dtype == bool
    assert pd.api.types.is_integer_dtype(df["year"])
    assert all(pd.api.types.is_float_dtype(df[c]) for c in df.columns if c not in ("year", "is_projection"))
    assert "province" not in df.columns


def test_no_leakage_columns_in_features():
    b = load_pak_population_projections(as_frame=True)
    for col in LEAKS + ["year", TARGET]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 56 - 15


def test_births_identity_not_computable_from_features():
    # births = 2 * (jul1 - jan1) + deaths - net_migration holds in the frame ...
    b = load_pak_population_projections(as_frame=True)
    df = b.frame
    rebuilt = (2 * (df["population_jul1_thousands"] - df["population_jan1_thousands"])
               + df["deaths_thousands"] - df["net_migration_thousands"])
    assert np.allclose(rebuilt, df["births_thousands"], atol=0.05)
    # ... so at least one of its four terms must stay out of X
    terms = {"population_jul1_thousands", "population_jan1_thousands",
             "deaths_thousands", "net_migration_thousands"}
    assert not terms <= set(b.feature_names)


def test_return_X_y():
    X, y = load_pak_population_projections(return_X_y=True)
    assert isinstance(X, np.ndarray)  # every feature numeric -> numpy under "auto"
    assert X.shape == (151, 41) and y.shape == (151,)
    X, y = load_pak_population_projections(return_X_y=True, as_frame=True)
    assert isinstance(X, pd.DataFrame) and len(X) == len(y) == 151
    b = load_pak_population_projections(target="life_expectancy_birth_years", as_frame=True)
    assert b.target_column == "life_expectancy_birth_years"


def test_values_plausible():
    df = load_pak_population_projections(as_frame=True).frame.set_index("year")
    assert list(df.index) == list(range(1950, 2101))
    assert (df["is_projection"] == (df.index >= 2024)).all()
    # only documented gaps: doubling time is blank once growth <= 0.5 %/yr (2080-2100)
    na = df.isna().sum()
    assert na[na > 0].to_dict() == {"doubling_time_years": 21}
    assert list(df.index[df["doubling_time_years"].isna()]) == list(range(2080, 2101))
    # exact values from the WPP2024 CSV (thousands of people)
    assert df.loc[1950, "population_jul1_thousands"] == 35849.26
    assert df.loc[2023, "population_jul1_thousands"] == 247504.495
    assert df.loc[2100, "population_jul1_thousands"] == 511000.618
    assert df.loc[1950, TARGET] == 6.8 and df.loc[2100, TARGET] == 1.9318
    assert df.loc[2023, "life_expectancy_birth_years"] == 67.649
    # internal identities of the UN table
    assert np.allclose(df["population_male_jul1_thousands"] + df["population_female_jul1_thousands"],
                       df["population_jul1_thousands"], atol=0.01)
    nxt = df["population_jan1_thousands"].shift(-1)
    assert np.allclose((nxt - df["population_jan1_thousands"]).dropna(),
                       df["population_change_thousands"].iloc[:-1], atol=0.01)
    assert np.allclose(df["births_thousands"] - df["deaths_thousands"],
                       df["natural_change_thousands"], atol=0.01)
    # ranges: fertility declines, life expectancy rises, women outlive men after 1990
    assert df[TARGET].between(1.5, 7.0).all()
    assert df.loc[2050, TARGET] < df.loc[2023, TARGET] < df.loc[1990, TARGET]
    assert df["life_expectancy_birth_years"].between(30, 85).all()
    assert (df.loc[1990:, "life_expectancy_birth_female_years"]
            > df.loc[1990:, "life_expectancy_birth_male_years"]).all()
    assert (df["population_jul1_thousands"].diff().dropna() > 0).all()  # still growing in 2100
    assert df["infant_mortality_per_1000_births"].between(5, 250).all()
