from app.core.agent_models import DecisionResult, ExecutionResult


class ExecutionAgent:
    name = "Execution and Orchestration Agent"

    def execute(
        self,
        decision: DecisionResult,
        approved: bool | None = None,
    ) -> ExecutionResult:

        if decision.requires_approval or decision.action in {
            "stop_machine",
            "schedule_maintenance",
        }:
            if approved is None:
                return ExecutionResult(
                    machine_id=decision.machine_id,
                    action=decision.action,
                    status="pending_approval",
                    message="Waiting for supervisor approval.",
                )

            if approved is not True:
                return ExecutionResult(
                    machine_id=decision.machine_id,
                    action=decision.action,
                    status="rejected",
                    message="Supervisor rejected the proposed action.",
                )

        messages = {
            "continue_operation": "Routine operation continued.",
            "increase_monitoring": "Enhanced monitoring simulated.",
            "schedule_maintenance": "Maintenance request simulated.",
            "stop_machine": "Machine shutdown simulated.",
        }

        return ExecutionResult(
            machine_id=decision.machine_id,
            action=decision.action,
            status="completed",
            message=messages[decision.action],
        )
