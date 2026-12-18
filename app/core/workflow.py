from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.decision import DecisionMakingAgent
from app.agents.execution import ExecutionAgent
from app.agents.monitoring import MonitoringAgent
from app.agents.predictive import PredictiveIntelligenceAgent
from app.core.agent_models import (
    DecisionResult,
    ExecutionResult,
    MonitoringResult,
    PredictionResult,
)
from app.core.models import SensorReading


class FactoryState(TypedDict, total=False):
    reading: SensorReading
    monitoring: MonitoringResult
    prediction: PredictionResult
    decision: DecisionResult
    execution: ExecutionResult


def monitoring_node(state: FactoryState):
    result = MonitoringAgent().analyze(state["reading"])
    return {"monitoring": result}


def predictive_node(state: FactoryState):
    result = PredictiveIntelligenceAgent().analyze(
        state["monitoring"],
        state["reading"],
    )
    return {"prediction": result}


def decision_node(state: FactoryState):
    result = DecisionMakingAgent().decide(
        state["monitoring"],
        state["prediction"],
    )
    return {"decision": result}


def execution_node(state: FactoryState):
    result = ExecutionAgent().execute(state["decision"])
    return {"execution": result}


def build_workflow():
    graph = StateGraph(FactoryState)

    graph.add_node("monitoring", monitoring_node)
    graph.add_node("predictive", predictive_node)
    graph.add_node("decision", decision_node)
    graph.add_node("execution", execution_node)

    graph.add_edge(START, "monitoring")
    graph.add_edge("monitoring", "predictive")
    graph.add_edge("predictive", "decision")
    graph.add_edge("decision", "execution")
    graph.add_edge("execution", END)

    return graph.compile()


factory_workflow = build_workflow()
