from pathlib import Path

from pxr import Gf, Sdf, Usd, UsdGeom

from app.core.agent_models import MonitoringResult
from app.core.config import MACHINES
from app.core.models import SensorReading

STATUS_COLORS = {
    "unknown": (0.39, 0.45, 0.55),
    "normal": (0.15, 0.65, 0.30),
    "warning": (0.95, 0.70, 0.10),
    "critical": (0.85, 0.12, 0.12),
    "stopped": (0.40, 0.40, 0.40),
}

MACHINE_POSITIONS = {
    "M-101": (-4, 2),
    "M-102": (4, 2),
    "M-103": (-4, -2),
    "M-104": (4, -2),
}

MACHINE_SCALES = {
    "M-101": (1.2, 0.8, 0.8),
    "M-102": (1.0, 1.0, 1.5),
    "M-103": (2.0, 0.6, 0.5),
    "M-104": (0.8, 0.8, 1.2),
}


class FactoryDigitalTwin:
    def __init__(self):
        self.stage = Usd.Stage.CreateInMemory()

        UsdGeom.SetStageUpAxis(
            self.stage, UsdGeom.Tokens.z
        )
        UsdGeom.SetStageMetersPerUnit(self.stage, 1.0)

        root = UsdGeom.Xform.Define(
            self.stage, "/Factory"
        )

        self.stage.SetDefaultPrim(root.GetPrim())

        self._create_floor()
        self._create_machines()

    def _create_floor(self):
        floor = UsdGeom.Cube.Define(
            self.stage, "/Factory/Floor"
        )

        floor.AddScaleOp().Set(
            Gf.Vec3f(8, 5, 0.1)
        )

        floor.CreateDisplayColorAttr().Set(
            [Gf.Vec3f(0.45, 0.48, 0.52)]
        )

    def _create_machines(self):
        UsdGeom.Xform.Define(
            self.stage, "/Factory/Machines"
        )

        for machine in MACHINES:
            machine_id = machine["machine_id"]
            path = self.machine_path(machine_id)

            cube = UsdGeom.Cube.Define(
                self.stage, path
            )

            x, y = MACHINE_POSITIONS[machine_id]
            scale = MACHINE_SCALES[machine_id]

            cube.AddTranslateOp().Set(
                Gf.Vec3d(x, y, scale[2] + 0.1)
            )

            cube.AddScaleOp().Set(
                Gf.Vec3f(*scale)
            )

            cube.CreateDisplayColorAttr().Set(
                [Gf.Vec3f(*STATUS_COLORS["unknown"])]
            )

            prim = cube.GetPrim()

            attributes = {
                "machineId": machine_id,
                "machineName": machine["name"],
                "productionLine": machine["production_line"],
                "status": "unknown",
            }

            for name, value in attributes.items():
                prim.CreateAttribute(
                    f"factory:{name}",
                    Sdf.ValueTypeNames.String,
                ).Set(value)

    @staticmethod
    def machine_path(machine_id: str) -> str:
        if machine_id not in MACHINE_POSITIONS:
            raise ValueError(
                f"Unknown machine: {machine_id}"
            )

        name = machine_id.replace("-", "_")
        return f"/Factory/Machines/{name}"

    def update_machine(
        self,
        reading: SensorReading,
        monitoring: MonitoringResult,
    ):
        if reading.machine_id != monitoring.machine_id:
            raise ValueError("Machine IDs do not match")

        path = self.machine_path(reading.machine_id)
        prim = self.stage.GetPrimAtPath(path)

        prim.GetAttribute("factory:status").Set(
            monitoring.status
        )

        geometry = UsdGeom.Gprim(prim)

        geometry.GetDisplayColorAttr().Set(
            [Gf.Vec3f(*STATUS_COLORS[monitoring.status])]
        )

        sensors = {
            "temperature": reading.temperature,
            "vibration": reading.vibration,
            "pressure": reading.pressure,
            "load": reading.load,
            "rpm": reading.rpm,
        }

        for name, value in sensors.items():
            prim.CreateAttribute(
                f"sensor:{name}",
                Sdf.ValueTypeNames.Double,
            ).Set(float(value))

        prim.CreateAttribute(
            "sensor:timestamp",
            Sdf.ValueTypeNames.String,
        ).Set(reading.timestamp.isoformat())

    def export(self, destination: str | Path) -> Path:
        path = Path(destination)

        if path.suffix.lower() not in {".usd", ".usda", ".usdc"}:
            raise ValueError("Invalid USD file extension")

        path.parent.mkdir(parents=True, exist_ok=True)

        if not self.stage.GetRootLayer().Export(str(path)):
            raise RuntimeError("USD export failed")

        return path
