import pytest
from pxr import Usd

from app.agents.monitoring import MonitoringAgent
from app.digital_twin.factory_twin import FactoryDigitalTwin
from app.simulation.factory import FactorySimulator


def test_factory_root():
    twin = FactoryDigitalTwin()

    assert twin.stage.GetDefaultPrim().GetName() == "Factory"


@pytest.mark.parametrize(
    "machine_id",
    ["M-101", "M-102", "M-103", "M-104"],
)
def test_machine_exists(machine_id):
    twin = FactoryDigitalTwin()

    prim = twin.stage.GetPrimAtPath(
        twin.machine_path(machine_id)
    )

    assert prim.IsValid()


def test_machine_status_update():
    twin = FactoryDigitalTwin()

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "overheating"
    )

    monitoring = MonitoringAgent().analyze(reading)

    twin.update_machine(reading, monitoring)

    prim = twin.stage.GetPrimAtPath(
        twin.machine_path("M-101")
    )

    assert prim.GetAttribute("factory:status").Get() == "critical"


def test_sensor_attribute_update():
    twin = FactoryDigitalTwin()

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101"
    )

    monitoring = MonitoringAgent().analyze(reading)

    twin.update_machine(reading, monitoring)

    prim = twin.stage.GetPrimAtPath(
        twin.machine_path("M-101")
    )

    assert (
        prim.GetAttribute("sensor:temperature").Get()
        == reading.temperature
    )


def test_unknown_machine():
    with pytest.raises(ValueError):
        FactoryDigitalTwin.machine_path("INVALID")


def test_usd_export(tmp_path):
    twin = FactoryDigitalTwin()

    path = twin.export(tmp_path / "factory.usda")

    assert path.exists()

    stage = Usd.Stage.Open(str(path))

    assert stage.GetDefaultPrim().GetName() == "Factory"


def test_invalid_export_extension(tmp_path):
    twin = FactoryDigitalTwin()

    with pytest.raises(ValueError):
        twin.export(tmp_path / "factory.txt")
