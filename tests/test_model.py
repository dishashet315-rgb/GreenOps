
import os
import joblib
import numpy as np

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "energy_model.pkl"
)

def test_model_file_exists():
    assert os.path.exists(MODEL_PATH)

def test_model_can_be_loaded():
    model = joblib.load(MODEL_PATH)
    assert model is not None

def test_model_prediction():
    model = joblib.load(MODEL_PATH)

    sample = np.array([[50, 60]])
    prediction = model.predict(sample)

    assert len(prediction) == 1
    assert np.isfinite(prediction[0])
    assert prediction[0] >= 0

def test_model_has_expected_features():
    model = joblib.load(MODEL_PATH)
    assert model.n_features_in_ == 2
