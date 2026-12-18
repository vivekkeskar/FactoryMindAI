from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

SENSOR_LIMITS = {
    "temperature": {"warning": 75.0, "critical": 90.0},
    "vibration": {"warning": 4.5, "critical": 7.0},
    "pressure": {"warning": 8.0, "critical": 10.0},
    "load": {"warning": 85.0, "critical": 95.0},
}

MACHINES = [
    {
        "machine_id": "M-101",
        "name": "Industrial Motor",
        "production_line": "Assembly Line A",
    },
    {
        "machine_id": "M-102",
        "name": "Hydraulic Press",
        "production_line": "Assembly Line A",
    },
    {
        "machine_id": "M-103",
        "name": "Conveyor System",
        "production_line": "Packaging Line B",
    },
    {
        "machine_id": "M-104",
        "name": "Robotic Arm",
        "production_line": "Assembly Line B",
    },
]
