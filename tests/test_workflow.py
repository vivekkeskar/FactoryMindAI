import pytest

from app.agents.execution import ExecutionAgent
from app.core.workflow import factory_workflow
from app.simulation.factory import FactorySimulator


def run_scenario(scenario):
    factory = FactorySimulator(seed=42)
    reading = factory.generate_reading("M-101", scenario)
    return factory_workflow.invoke({"reading": reading})


def test_normal_workflow():
    result = run_scenario("normal")

    assert result["monitoring"].status == "normal"
    assert result["decision"].action == "continue_operation"
    assert result["execution"].status == "completed"


@pytest.mark.parametrize(
    "scenario",
    ["overheating", "high_vibration", "pressure_fault", "overload"],
)
def test_critical_workflow(scenario):
    result = run_scenario(scenario)

    assert result["monitoring"].status == "critical"
    assert result["decision"].action == "stop_machine"
    assert result["decision"].requires_approval
    assert result["execution"].status == "pending_approval"


def test_supervisor_approval():
    result = run_scenario("overheating")

    execution = ExecutionAgent().execute(
        result["decision"], approved=True
    )

    assert execution.status == "completed"
    assert execution.simulated


def test_supervisor_rejection():
    result = run_scenario("overheating")

    execution = ExecutionAgent().execute(
        result["decision"], approved=False
    )

    assert execution.status == "rejected"


def test_missing_approval():
    result = run_scenario("overheating")

    execution = ExecutionAgent().execute(result["decision"])

    assert execution.status == "pending_approval"
