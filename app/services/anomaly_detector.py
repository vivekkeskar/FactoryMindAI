import numpy as np
from sklearn.ensemble import IsolationForest

from app.core.models import SensorReading
from app.simulation.factory import FactorySimulator


class MachineAnomalyDetector:
    features = (
        "temperature",
        "vibration",
        "pressure",
        "load",
        "rpm",
    )

    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=42,
            n_jobs=1,
        )

        self.is_trained = False

    def extract_features(self, reading: SensorReading):
        return [
            getattr(reading, feature)
            for feature in self.features
        ]

    def train(self, samples: int = 500):
        if samples < 100:
            raise ValueError("At least 100 training samples required")

        simulator = FactorySimulator(seed=42)

        readings = [
            simulator.generate_reading("M-101", "normal")
            for _ in range(samples)
        ]

        training_data = np.array([
            self.extract_features(reading)
            for reading in readings
        ])

        self.model.fit(training_data)
        self.is_trained = True

    def predict(self, reading: SensorReading) -> dict:
        if not self.is_trained:
            raise RuntimeError("Anomaly detector is not trained")

        features = np.array([
            self.extract_features(reading)
        ])

        prediction = self.model.predict(features)[0]
        score = self.model.decision_function(features)[0]

        return {
            "machine_id": reading.machine_id,
            "is_anomaly": bool(prediction == -1),
            "anomaly_score": round(float(-score), 4),
            "algorithm": "Isolation Forest",
        }
