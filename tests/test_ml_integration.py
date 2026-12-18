import pytest

from app.core.workflow import factory_workflow
from app.simulation.factory import FactorySimulator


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
def test_workflow_contains_ml_result(scenario):
    factory = FactorySimulator(seed=100)
    reading = factory.generate_reading("M-101", scenario)

    result = factory_workflow.invoke({"reading": reading})
    prediction = result["prediction"]

    assert prediction.ml_anomaly is not None
    assert prediction.ml_anomaly_score is not None
    assert prediction.ml_algorithm == "Isolation Forest"
    assert 0 <= prediction.risk_score <= 100


def test_ml_does_not_bypass_approval():
    factory = FactorySimulator(seed=42)
    reading = factory.generate_reading("M-101", "overheating")

    result = factory_workflow.invoke({"reading": reading})

    assert result["decision"].requires_approval
    assert result["execution"].status == "pending_approval"
