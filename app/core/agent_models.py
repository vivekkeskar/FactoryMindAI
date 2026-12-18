from typing import Literal

from pydantic import BaseModel, Field


class Anomaly(BaseModel):
    sensor: str
    value: float
    threshold: float
    severity: Literal["warning", "critical"]
    message: str


class MonitoringResult(BaseModel):
    machine_id: str
    status: Literal["normal", "warning", "critical"]
    anomalies: list[Anomaly] = Field(default_factory=list)
    summary: str


class PredictionResult(BaseModel):
    machine_id: str
    risk_score: float = Field(ge=0, le=100)
    risk_level: Literal["low", "medium", "high", "critical"]
    possible_faults: list[str] = Field(default_factory=list)
    maintenance_required: bool
    ml_anomaly: bool | None = None
    ml_anomaly_score: float | None = None
    ml_algorithm: str | None = None
    summary: str


class DecisionResult(BaseModel):
    machine_id: str
    action: Literal[
        "continue_operation",
        "increase_monitoring",
        "schedule_maintenance",
        "stop_machine",
    ]
    priority: Literal["low", "medium", "high", "urgent"]
    reason: str
    requires_approval: bool
    recommendations: list[str] = Field(default_factory=list)


class ExecutionResult(BaseModel):
    machine_id: str
    action: str
    status: Literal[
        "completed",
        "pending_approval",
        "rejected",
    ]
    message: str
    simulated: bool = True
