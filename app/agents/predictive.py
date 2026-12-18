from app.core.agent_models import MonitoringResult, PredictionResult
from app.core.models import SensorReading
from app.services.ml_service import get_anomaly_detector

FAULT_TYPES = {
    "temperature": "Cooling system or thermal fault",
    "vibration": "Bearing wear or mechanical imbalance",
    "pressure": "Hydraulic or pressure regulation fault",
    "load": "Excessive mechanical or electrical load",
}


class PredictiveIntelligenceAgent:
    name = "Predictive Intelligence Agent"

    def analyze(
        self,
        monitoring: MonitoringResult,
        reading: SensorReading | None = None,
    ) -> PredictionResult:

        score = 0.0
        faults = []

        for anomaly in monitoring.anomalies:
            weight = 65 if anomaly.severity == "critical" else 20

            deviation = (
                (anomaly.value - anomaly.threshold)
                / anomaly.threshold
            )

            score += weight + min(deviation * 20, 20)

            fault = FAULT_TYPES.get(anomaly.sensor)

            if fault and fault not in faults:
                faults.append(fault)

        ml_result = None

        if reading is not None:
            if reading.machine_id != monitoring.machine_id:
                raise ValueError("Machine IDs do not match")

            detector = get_anomaly_detector()
            ml_result = detector.predict(reading)

            if ml_result["is_anomaly"]:
                score += 15

        score = round(min(score, 100), 2)

        if score >= 85:
            risk_level = "critical"
        elif score >= 60:
            risk_level = "high"
        elif score >= 25:
            risk_level = "medium"
        else:
            risk_level = "low"

        maintenance_required = (
            monitoring.status == "critical" or score >= 60
        )

        if faults:
            summary = (
                f"{monitoring.machine_id} has {risk_level} "
                f"estimated operational risk. "
                f"Potential issues: {', '.join(faults)}."
            )
        else:
            summary = (
                f"No threshold-based fault indicators detected "
                f"for {monitoring.machine_id}."
            )

        if ml_result and ml_result["is_anomaly"]:
            summary += (
                " Isolation Forest detected an unusual "
                "sensor pattern. Further inspection is advised."
            )

        return PredictionResult(
            machine_id=monitoring.machine_id,
            risk_score=score,
            risk_level=risk_level,
            possible_faults=faults,
            maintenance_required=maintenance_required,
            summary=summary,
            ml_anomaly=(
                ml_result["is_anomaly"] if ml_result else None
            ),
            ml_anomaly_score=(
                ml_result["anomaly_score"] if ml_result else None
            ),
            ml_algorithm=(
                ml_result["algorithm"] if ml_result else None
            ),
        )
