from app.core.agent_models import (
    DecisionResult,
    MonitoringResult,
    PredictionResult,
)


class DecisionMakingAgent:
    name = "Decision-Making Agent"

    def decide(
        self,
        monitoring: MonitoringResult,
        prediction: PredictionResult,
    ) -> DecisionResult:

        if monitoring.machine_id != prediction.machine_id:
            raise ValueError("Machine IDs do not match")

        if monitoring.status == "critical":
            action = "stop_machine"
            priority = "urgent"
            approval = True
            reason = "Critical sensor limits have been exceeded."
            recommendations = [
                "Request supervisor approval for simulated shutdown.",
                "Inspect affected components before restarting.",
                *prediction.possible_faults,
            ]

        elif prediction.maintenance_required:
            action = "schedule_maintenance"
            priority = "high"
            approval = True
            reason = "Estimated operational risk requires inspection."
            recommendations = [
                "Arrange a maintenance inspection.",
                *prediction.possible_faults,
            ]

        elif monitoring.status == "warning":
            action = "increase_monitoring"
            priority = "medium"
            approval = False
            reason = "Warning-level sensor readings detected."
            recommendations = [
                "Increase sensor observation frequency.",
                "Review machine load and operating conditions.",
            ]

        else:
            action = "continue_operation"
            priority = "low"
            approval = False
            reason = "All monitored readings are within limits."
            recommendations = [
                "Continue routine monitoring.",
            ]

        return DecisionResult(
            machine_id=monitoring.machine_id,
            action=action,
            priority=priority,
            reason=reason,
            requires_approval=approval,
            recommendations=recommendations,
        )
