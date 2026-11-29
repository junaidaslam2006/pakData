"""pakdata quickstart: train a first model on real Pakistani data.

Run:  python examples/quickstart.py
"""

import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import pakdata

print(pakdata.list_datasets()[["name", "task", "default_target"]].to_string(index=False))


def fit_and_score(X_train, X_test, y_train, y_test, model):
    """One-hot encode text/category columns, scale numbers, then fit."""
    cat = [c for c in X_train.columns if not pd.api.types.is_numeric_dtype(X_train[c])]
    num = [c for c in X_train.columns if c not in cat]
    pre = make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore"), cat),
        (make_pipeline(StandardScaler()), num),
    )
    pipe = make_pipeline(pre, model).fit(X_train.fillna(X_train[num].median()), y_train)
    pred = pipe.predict(X_test.fillna(X_train[num].median()))
    return r2_score(y_test, pred), mean_absolute_error(y_test, pred)


# 1) Linear regression: predict a city's daily maximum temperature --------------
weather = pakdata.load_pak_weather(as_frame=True)
X, y = weather.data, weather.target
years = weather.frame["year"]
train, test = years <= 2023, years >= 2024          # time split: train on the past, test on the future
r2, mae = fit_and_score(X[train], X[test], y[train], y[test], LinearRegression())
print(f"\n[pak_weather] LinearRegression  R2={r2:.3f}  MAE={mae:.2f} C  (test = 2024-2025)")

# 2) Lahore smog: predict daily PM2.5 from weather ------------------------------
aq = pakdata.load_pak_air_quality(as_frame=True)
ok = aq.target.notna()                               # 40 rows are empty at the source (CAMS outage)
X, y = aq.data[ok], aq.target[ok]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)
r2, mae = fit_and_score(X_tr, X_te, y_tr, y_te, RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=-1))
print(f"[pak_air_quality] RandomForest  R2={r2:.3f}  MAE={mae:.1f} ug/m3")

# 3) Census 2023: what explains district literacy? -------------------------------
census = pakdata.load_pak_census_districts(as_frame=True)
X_tr, X_te, y_tr, y_te = train_test_split(census.data, census.target, test_size=0.25, random_state=0)
r2, mae = fit_and_score(X_tr, X_te, y_tr, y_te, LinearRegression())
print(f"[pak_census_districts] LinearRegression  R2={r2:.3f}  MAE={mae:.1f} percentage points")

# 4) Any dataset, any target: wheat yield over time ------------------------------
crops = pakdata.load_pak_crops(as_frame=True).frame
wheat = crops[crops["crop"] == "Wheat"]
slope = np.polyfit(wheat["year"], wheat["yield_kg_per_ha"], 1)[0]
print(f"[pak_crops] Pakistan wheat yield has grown by about {slope:.0f} kg/ha per year since 1961")

# Every dataset ships a full data card: sources, units, caveats, suggested tasks
print("\n" + census.DESCR[:600] + " ...")
