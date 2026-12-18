from app.simulation.factory import FactorySimulator
from dashboard import api_client
from dashboard.factory_scene import build_factory_scene


def test_dashboard_api_functions():
    functions = [
        "get_health",
        "get_machines",
        "get_history",
        "run_analysis",
        "resolve_approval",
        "generate_report",
        "download_digital_twin",
    ]

    for name in functions:
        assert callable(getattr(api_client, name))


def test_factory_scene_generation():
    machines = [
        machine.model_dump()
        for machine in FactorySimulator().get_machines()
    ]

    figure = build_factory_scene(machines, {})

    assert len(figure.data) > 4


def test_factory_scene_machine_labels():
    machines = [
        machine.model_dump()
        for machine in FactorySimulator().get_machines()
    ]

    figure = build_factory_scene(machines, {})

    labels = [
        str(label)
        for trace in figure.data
        if trace.type == "scatter3d" and trace.text is not None
        for label in trace.text
    ]

    for machine in machines:
        assert any(
            machine["machine_id"] in label
            for label in labels
        )
