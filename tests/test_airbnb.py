import json
import pickle
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import app
from data_io import load_listings
from modeling import FEATURES, make_pipeline, split_listings


@pytest.fixture
def listing():
    path = Path(__file__).parents[1] / "request.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def listings(listing):
    rows = []
    for guests in range(1, 7):
        for room, base in [("Private room", 50), ("Entire home/apt", 100)]:
            rows.append({**listing, "accommodates": guests, "room_type": room,
                         "price": base + 20 * guests})
    return pd.DataFrame(rows)


@pytest.fixture
def model(listings):
    pipeline = make_pipeline()
    pipeline.set_params(model__regressor__n_estimators=5)
    return pipeline.fit(listings[FEATURES], listings["price"])


def test_read_and_split(listings):
    listings.loc[0, "price"] = 0
    csv = listings.to_csv(index=False).encode()
    with patch("data_io.boto3.client") as client:
        client.return_value.get_object.return_value = {"Body": BytesIO(csv)}
        data = load_listings()

    pd.testing.assert_frame_equal(data, listings)
    X_train, X_test, y_train, y_test = split_listings(data)
    assert list(X_train.columns) == list(X_test.columns) == FEATURES
    assert X_train.index.intersection(X_test.index).empty
    pd.testing.assert_series_equal(pd.concat([y_train, y_test]).sort_index(), listings.loc[1:, "price"])


def test_pipeline(model, listings):
    X = listings.loc[:2, FEATURES].copy()
    X["beds"] = [np.nan, 3, 5]
    X.loc[1, "neighbourhood_cleansed"] = "Camden"
    transformed = model.named_steps["prepare"].transform(X)
    assert transformed[0, FEATURES.index("beds")] == listings["beds"].median()
    np.testing.assert_array_equal(transformed[1:, FEATURES.index("beds")], [3, 5])
    predictions = model.predict(X)
    assert predictions.shape == (len(X),)
    assert np.isfinite(predictions).all()


def test_saved_pipeline(model, listings, tmp_path):
    path = tmp_path / "model.pkl"
    X = listings[FEATURES]
    before = model.predict(X)
    path.write_bytes(pickle.dumps(model))
    restored = pickle.loads(path.read_bytes())
    np.testing.assert_allclose(restored.predict(X), before)


def test_predict(model, listing, tmp_path, monkeypatch):
    path = tmp_path / "model.pkl"
    path.write_bytes(pickle.dumps(model))
    monkeypatch.setenv("MODEL_PATH", str(path))
    expected = model.predict(pd.DataFrame([listing]))[0]
    with TestClient(app) as client:
        response = client.post("/predict", json=listing)
    assert response.status_code == 200
    assert response.json() == {"price_gbp": round(float(expected), 2)}
