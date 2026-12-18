from app.core.workflow import factory_workflow
from app.services.database import FactoryDatabase
from app.simulation.factory import FactorySimulator


class FactoryService:
    def __init__(self, database: FactoryDatabase):
        self.database = database

    def analyze(
        self,
        machine_id: str,
        scenario: str = "normal",
    ) -> dict:

        simulator = FactorySimulator()

        reading = simulator.generate_reading(
            machine_id,
            scenario,
        )

        result = factory_workflow.invoke(
            {"reading": reading}
        )

        return self.database.save_analysis(
            scenario,
            result,
        )
