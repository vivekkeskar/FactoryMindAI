from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class MachineStatus(str, Enum):
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    STOPPED = "stopped"


class SensorReading(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    machine_id: str = Field(min_length=1)
    temperature: float = Field(ge=-40, le=250)
    vibration: float = Field(ge=0, le=100)
    pressure: float = Field(ge=0, le=50)
    load: float = Field(ge=0, le=100)
    rpm: int = Field(ge=0, le=10000)

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )


class Machine(BaseModel):
    machine_id: str
    name: str
    production_line: str
    status: MachineStatus = MachineStatus.NORMAL
