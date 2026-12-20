from unittest.mock import Mock, patch

import pytest
from langchain_core.documents import Document

from app.core.workflow import factory_workflow
from app.knowledge.vector_store import load_documents
from app.services.reasoning import NemotronReasoningService
from app.services.retrieval import MaintenanceRetriever
from app.simulation.factory import FactorySimulator


def test_knowledge_documents():
    documents = load_documents()

    assert len(documents) == 8
    assert all(doc.page_content for doc in documents)


def test_unique_document_ids():
    ids = [
        doc.metadata["source"]
        for doc in load_documents()
    ]

    assert len(ids) == len(set(ids))


def test_empty_query():
    with pytest.raises(ValueError):
        MaintenanceRetriever().search("")


def test_invalid_retrieval_limit():
    with pytest.raises(ValueError):
        MaintenanceRetriever().search("motor", limit=0)


@patch("app.services.retrieval.ensure_knowledge_indexed")
@patch("app.services.retrieval.get_vector_store")
def test_retrieval(mock_store, mock_index):
    mock_index.return_value = 8
    mock_store.return_value.similarity_search.return_value = [
        Document(
            page_content="Review motor cooling.",
            metadata={
                "source": "KB-001",
                "title": "Motor Overheating",
                "category": "temperature",
            },
        )
    ]

    results = MaintenanceRetriever().search("overheating")

    assert len(results) == 1
    assert results[0]["source"] == "KB-001"
    mock_index.assert_called_once_with()


@patch("app.services.reasoning.get_llm")
@patch("app.services.reasoning.MaintenanceRetriever")
def test_rag_reasoning(mock_retriever, mock_llm):
    mock_retriever.return_value.search.return_value = [
        {
            "source": "KB-001",
            "title": "Motor Overheating",
            "category": "temperature",
            "content": "Review cooling performance.",
        }
    ]

    mock_llm.return_value.invoke.return_value = Mock(
        content="Request a cooling system inspection."
    )

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "overheating"
    )

    result = factory_workflow.invoke({"reading": reading})

    report = NemotronReasoningService().explain_with_knowledge(
        result["monitoring"],
        result["prediction"],
        result["decision"],
    )

    assert report["explanation"]
    assert report["sources"][0]["source"] == "KB-001"
    assert result["execution"].status == "pending_approval"

    messages = mock_llm.return_value.invoke.call_args.args[0]

    assert "KB-001" in messages[1].content
    assert "Review cooling performance." in messages[1].content


@patch("app.knowledge.vector_store.index_knowledge")
@patch("app.knowledge.vector_store.get_vector_store")
def test_automatic_indexing_empty_store(mock_store, mock_index):
    from app.knowledge.vector_store import ensure_knowledge_indexed

    mock_store.return_value.get.return_value = {"ids": []}
    mock_index.return_value = 8

    assert ensure_knowledge_indexed() == 8
    mock_index.assert_called_once_with()


@patch("app.knowledge.vector_store.index_knowledge")
@patch("app.knowledge.vector_store.get_vector_store")
def test_automatic_indexing_existing_store(mock_store, mock_index):
    from app.knowledge.vector_store import ensure_knowledge_indexed

    ids = [
        document.metadata["source"]
        for document in load_documents()
    ]

    mock_store.return_value.get.return_value = {"ids": ids}

    assert ensure_knowledge_indexed() == 8
    mock_index.assert_not_called()


@patch("app.services.reasoning.get_llm")
@patch("app.services.reasoning.MaintenanceRetriever")
def test_reasoning_when_retrieval_fails(mock_retriever, mock_llm):
    mock_retriever.return_value.search.side_effect = RuntimeError(
        "NVIDIA embedding service unavailable"
    )

    mock_llm.return_value.invoke.return_value = Mock(
        content="Inspect the cooling system after supervisor approval."
    )

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "overheating"
    )

    result = factory_workflow.invoke({"reading": reading})

    report = NemotronReasoningService().explain_with_knowledge(
        result["monitoring"],
        result["prediction"],
        result["decision"],
    )

    assert report["explanation"]
    assert report["retrieval_status"] == "unavailable"
    assert report["sources"] == []
    assert result["execution"].status == "pending_approval"

    mock_llm.return_value.invoke.assert_called_once()

    messages = mock_llm.return_value.invoke.call_args.args[0]
    assert "Knowledge retrieval is unavailable" in messages[1].content


@patch("app.services.reasoning.get_llm")
@patch("app.services.reasoning.MaintenanceRetriever")
def test_reasoning_with_empty_retrieval(mock_retriever, mock_llm):
    mock_retriever.return_value.search.return_value = []

    mock_llm.return_value.invoke.return_value = Mock(
        content="Continue monitoring the machine."
    )

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "normal"
    )

    result = factory_workflow.invoke({"reading": reading})

    report = NemotronReasoningService().explain_with_knowledge(
        result["monitoring"],
        result["prediction"],
        result["decision"],
    )

    assert report["retrieval_status"] == "unavailable"
    assert report["sources"] == []
    assert report["explanation"]


@patch("app.services.reasoning.get_llm")
@patch("app.services.reasoning.MaintenanceRetriever")
def test_reasoning_when_llm_also_fails(mock_retriever, mock_llm):
    mock_retriever.return_value.search.side_effect = RuntimeError(
        "Embedding service unavailable"
    )

    mock_llm.return_value.invoke.side_effect = RuntimeError(
        "NVIDIA reasoning service unavailable"
    )

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "overheating"
    )

    result = factory_workflow.invoke({"reading": reading})

    with pytest.raises(
        RuntimeError,
        match="NVIDIA reasoning service unavailable",
    ):
        NemotronReasoningService().explain_with_knowledge(
            result["monitoring"],
            result["prediction"],
            result["decision"],
        )


@patch("app.services.reasoning.get_llm")
def test_report_preserves_sensor_facts_and_approval(mock_llm):
    mock_llm.return_value.invoke.return_value = Mock(
        content="Inspect the cooling system."
    )

    reading = FactorySimulator(seed=42).generate_reading(
        "M-101", "overheating"
    )
    reading = reading.model_copy(
        update={"temperature": 101.84, "load": 89.39}
    )

    result = factory_workflow.invoke({"reading": reading})

    explanation = NemotronReasoningService().explain(
        result["monitoring"],
        result["prediction"],
        result["decision"],
    )

    assert "temperature: 101.84 °C" in explanation
    assert "load: 89.39 %" in explanation
    assert "threshold 90.00 °C, severity critical" in explanation
    assert "threshold 85.00 %, severity warning" in explanation
    assert "Supervisor approval is required" in explanation
    assert "All actions are simulated" in explanation
    assert "Inspect the cooling system." in explanation
