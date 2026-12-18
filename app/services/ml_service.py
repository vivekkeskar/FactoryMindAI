from functools import lru_cache

from app.services.anomaly_detector import MachineAnomalyDetector


@lru_cache(maxsize=1)
def get_anomaly_detector() -> MachineAnomalyDetector:
    detector = MachineAnomalyDetector()
    detector.train(samples=500)

    return detector
