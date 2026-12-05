import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC = ["latitude", "longitude", "accommodates", "bathrooms", "bedrooms", "beds", "minimum_nights"]
CATEGORICAL = ["neighbourhood_cleansed", "property_type", "room_type"]
FEATURES = NUMERIC + CATEGORICAL


def split_listings(data):
    data = data.loc[data["price"] > 0]
    return train_test_split(data[FEATURES], data["price"], test_size=0.2, random_state=42)


def make_preprocessor():
    categories = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("numbers", SimpleImputer(strategy="median"), NUMERIC),
        ("categories", categories, CATEGORICAL),
    ])


def make_regressor():
    forest = RandomForestRegressor(n_estimators=100, min_samples_leaf=4, random_state=42, n_jobs=2)
    return TransformedTargetRegressor(regressor=forest, func=np.log1p, inverse_func=np.expm1)


def make_pipeline():
    return Pipeline([("prepare", make_preprocessor()), ("model", make_regressor())])
