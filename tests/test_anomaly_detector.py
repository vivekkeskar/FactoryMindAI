import math

import pytest

from app.services.anomaly_detector import MachineAnomalyDetector
from app.simulation.factory import FactorySimulator


@pytest.fixture(scope="module")
def detector():
    model = MachineAnomalyDetector()
    model.train(samples=500)
    return model


def test_model_training(detector):
    assert detector.is_trained


def test_insufficient_training_samples():
    model = MachineAnomalyDetector()

    with pytest.raises(ValueError):
        model.train(samples=10)


def test_untrained_model():
    model = MachineAnomalyDetector()
    reading = FactorySimulator(seed=42).generate_reading("M-101")

    with pytest.raises(RuntimeError):
        model.predict(reading)


@pytest.mark.parametrize(
    "scenario",
    [
        "normal",
        "overheating",
        "high_vibration",
        "pressure_fault",
        "overload",
    ],
)
def test_prediction_format(detector, scenario):
    factory = FactorySimulator(seed=100)
    reading = factory.generate_reading("M-101", scenario)

    result = detector.predict(reading)

    assert result["machine_id"] == "M-101"
    assert isinstance(result["is_anomaly"], bool)
    assert math.isfinite(result["anomaly_score"])
    assert result["algorithm"] == "Isolation Forest"


def test_abnormal_reading_scores_higher(detector):
    factory = FactorySimulator(seed=100)

    normal = factory.generate_reading("M-101", "normal")
    abnormal = factory.generate_reading("M-101", "overload")

    normal_result = detector.predict(normal)
    abnormal_result = detector.predict(abnormal)

    assert (
        abnormal_result["anomaly_score"]
        > normal_result["anomaly_score"]
    )
