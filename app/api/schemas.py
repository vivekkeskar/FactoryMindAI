from typing import Literal

from pydantic import BaseModel, StrictBool


class AnalysisRequest(BaseModel):
    machine_id: Literal[
        "M-101",
        "M-102",
        "M-103",
        "M-104",
    ]

    scenario: Literal[
        "normal",
        "overheating",
        "high_vibration",
        "pressure_fault",
        "overload",
    ] = "normal"


class ApprovalRequest(BaseModel):
    approved: StrictBool
