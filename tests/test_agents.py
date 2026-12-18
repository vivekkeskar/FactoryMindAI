import pytest

from app.agents.monitoring import MonitoringAgent
from app.agents.predictive import PredictiveIntelligenceAgent
from app.core.models import SensorReading
from app.simulation.factory import FactorySimulator


@pytest.fixture
def factory():
    return FactorySimulator(seed=42)


@pytest.mark.parametrize(
    "scenario, expected_status",
    [
        ("normal", "normal"),
        ("overheating", "critical"),
        ("high_vibration", "critical"),
        ("pressure_fault", "critical"),
        ("overload", "critical"),
    ],
)
def test_monitoring_scenarios(factory, scenario, expected_status):
    reading = factory.generate_reading("M-101", scenario)
    result = MonitoringAgent().analyze(reading)

    assert result.status == expected_status


def test_normal_machine_risk(factory):
    reading = factory.generate_reading("M-101")
    monitoring = MonitoringAgent().analyze(reading)
    prediction = PredictiveIntelligenceAgent().analyze(monitoring)

    assert prediction.risk_level == "low"
    assert prediction.risk_score == 0
    assert not prediction.maintenance_required


def test_critical_machine_risk(factory):
    reading = factory.generate_reading("M-101", "overheating")
    monitoring = MonitoringAgent().analyze(reading)
    prediction = PredictiveIntelligenceAgent().analyze(monitoring)

    assert prediction.risk_level in ("high", "critical")
    assert prediction.maintenance_required


def test_unknown_machine(factory):
    with pytest.raises(ValueError):
        factory.generate_reading("INVALID")


def test_unknown_scenario(factory):
    with pytest.raises(ValueError):
        factory.generate_reading("M-101", "invalid")


def test_critical_threshold_boundary():
    reading = SensorReading(
        machine_id="M-101",
        temperature=90,
        vibration=2,
        pressure=5,
        load=60,
        rpm=1500,
    )

    result = MonitoringAgent().analyze(reading)

    assert result.status == "critical"


def test_risk_score_limit(factory):
    reading = factory.generate_reading("M-101", "overload")
    monitoring = MonitoringAgent().analyze(reading)
    prediction = PredictiveIntelligenceAgent().analyze(monitoring)

    assert 0 <= prediction.risk_score <= 100
