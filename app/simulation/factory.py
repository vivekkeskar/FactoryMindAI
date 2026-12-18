import random

from app.core.config import MACHINES
from app.core.models import Machine, SensorReading


class FactorySimulator:
    def __init__(self, seed: int | None = None):
        self.random = random.Random(seed)
        self.machines = {
            item["machine_id"]: Machine(**item)
            for item in MACHINES
        }

    def get_machines(self) -> list[Machine]:
        return list(self.machines.values())

    def generate_reading(
        self,
        machine_id: str,
        scenario: str = "normal",
    ) -> SensorReading:

        if machine_id not in self.machines:
            raise ValueError(f"Unknown machine: {machine_id}")

        scenarios = {
            "normal": {
                "temperature": (45, 65),
                "vibration": (1, 3),
                "pressure": (4, 6),
                "load": (45, 75),
                "rpm": (1200, 1600),
            },
            "overheating": {
                "temperature": (92, 110),
                "vibration": (2, 4),
                "pressure": (4, 7),
                "load": (80, 94),
                "rpm": (1400, 1800),
            },
            "high_vibration": {
                "temperature": (60, 74),
                "vibration": (7.5, 12),
                "pressure": (5, 7),
                "load": (65, 84),
                "rpm": (1500, 1900),
            },
            "pressure_fault": {
                "temperature": (55, 72),
                "vibration": (2, 4),
                "pressure": (10.5, 14),
                "load": (75, 84),
                "rpm": (1300, 1700),
            },
            "overload": {
                "temperature": (76, 89),
                "vibration": (4.6, 6.9),
                "pressure": (7, 9),
                "load": (96, 100),
                "rpm": (1700, 2100),
            },
        }

        if scenario not in scenarios:
            raise ValueError(f"Unknown scenario: {scenario}")

        ranges = scenarios[scenario]

        values = {
            name: round(self.random.uniform(*limits), 2)
            for name, limits in ranges.items()
            if name != "rpm"
        }

        return SensorReading(
            machine_id=machine_id,
            rpm=self.random.randint(*ranges["rpm"]),
            **values,
        )

    def generate_factory_readings(self) -> list[SensorReading]:
        return [
            self.generate_reading(machine_id)
            for machine_id in self.machines
        ]
