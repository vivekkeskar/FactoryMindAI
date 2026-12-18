from app.core.agent_models import MonitoringResult
from app.core.models import SensorReading
from app.digital_twin.factory_twin import FactoryDigitalTwin
from app.services.database import FactoryDatabase


class DigitalTwinService:
    def __init__(self, database: FactoryDatabase):
        self.database = database

    def generate_scene(self) -> str:
        twin = FactoryDigitalTwin()
        latest = {}

        for record in self.database.list_analyses(limit=100):
            latest.setdefault(record["machine_id"], record)

        for record in latest.values():
            result = record["result"]

            reading = SensorReading.model_validate(
                result["reading"]
            )

            monitoring = MonitoringResult.model_validate(
                result["monitoring"]
            )

            twin.update_machine(reading, monitoring)

        return twin.stage.GetRootLayer().ExportToString()
