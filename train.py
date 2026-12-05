import os
import pickle
from pathlib import Path

from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from data_io import load_listings
from modeling import make_pipeline, split_listings


def main():
    X_train, X_test, y_train, y_test = split_listings(load_listings())
    model = make_pipeline()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"Test MAE: {mean_absolute_error(y_test, pred):.2f} GBP")
    print(f"Test RMSE: {root_mean_squared_error(y_test, pred):.2f} GBP")

    path = Path(os.getenv("MODEL_PATH", "models/model.pkl"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".tmp").open("wb") as file:
        pickle.dump(model, file)
    path.with_suffix(".tmp").replace(path)


if __name__ == "__main__":
    main()
