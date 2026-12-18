from app.core.agent_models import Anomaly, MonitoringResult
from app.core.config import SENSOR_LIMITS
from app.core.models import SensorReading


class MonitoringAgent:
    name = "Monitoring Agent"

    def analyze(self, reading: SensorReading) -> MonitoringResult:
        anomalies = []

        for sensor, limits in SENSOR_LIMITS.items():
            value = getattr(reading, sensor)

            if value >= limits["critical"]:
                severity = "critical"
                threshold = limits["critical"]

            elif value >= limits["warning"]:
                severity = "warning"
                threshold = limits["warning"]

            else:
                continue

            anomalies.append(
                Anomaly(
                    sensor=sensor,
                    value=value,
                    threshold=threshold,
                    severity=severity,
                    message=(
                        f"{sensor.capitalize()} reading of {value} "
                        f"reached the {severity} limit of {threshold}."
                    ),
                )
            )

        if any(item.severity == "critical" for item in anomalies):
            status = "critical"
        elif anomalies:
            status = "warning"
        else:
            status = "normal"

        if anomalies:
            summary = (
                f"{reading.machine_id}: {len(anomalies)} abnormal "
                f"sensor reading(s) detected. Status: {status}."
            )
        else:
            summary = (
                f"{reading.machine_id} is operating within "
                "configured sensor limits."
            )

        return MonitoringResult(
            machine_id=reading.machine_id,
            status=status,
            anomalies=anomalies,
            summary=summary,
        )
