import logging
import os
import secrets
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response

from app.api.schemas import AnalysisRequest, ApprovalRequest
from app.core.agent_models import (
    DecisionResult,
    MonitoringResult,
    PredictionResult,
)
from app.services.database import FactoryDatabase
from app.services.factory_service import FactoryService
from app.services.reasoning import NemotronReasoningService
from app.services.twin_service import DigitalTwinService
from app.simulation.factory import FactorySimulator

app = FastAPI(
    title="FactoryMind AI",
    description="Agentic orchestration for a simulated smart factory",
    version="1.0.0",
)


@app.middleware("http")
async def protect_api(request: Request, call_next):
    public_paths = {
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/docs/oauth2-redirect",
    }

    if request.url.path in public_paths:
        return await call_next(request)

    token = os.getenv("FACTORY_API_TOKEN", "").strip()
    production = os.getenv("APP_ENV") == "production"

    if not token:
        if production:
            return JSONResponse(
                status_code=503,
                content={"detail": "API protection not configured"},
            )
        return await call_next(request)

    supplied = request.headers.get("X-Factory-Token", "")

    if not secrets.compare_digest(
        supplied.encode("utf-8"),
        token.encode("utf-8"),
    ):
        return JSONResponse(
            status_code=401,
            content={"detail": "Unauthorized request"},
        )

    return await call_next(request)


@lru_cache(maxsize=1)
def get_database():
    return FactoryDatabase()


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "FactoryMind AI",
        "simulation": True,
    }


@app.get("/machines")
def machines():
    return FactorySimulator().get_machines()


@app.post("/analyses", status_code=201)
def analyze(
    request: AnalysisRequest,
    database: Annotated[FactoryDatabase, Depends(get_database)],
):
    return FactoryService(database).analyze(
        request.machine_id,
        request.scenario,
    )


@app.get("/analyses")
def history(
    database: Annotated[FactoryDatabase, Depends(get_database)],
    limit: int = Query(default=50, ge=1, le=100),
):
    return database.list_analyses(limit)


@app.get("/analyses/{analysis_id}")
def analysis_details(
    analysis_id: str,
    database: Annotated[FactoryDatabase, Depends(get_database)],
):
    try:
        return database.get_analysis(analysis_id)
    except KeyError as exc:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found",
        ) from exc


@app.post("/analyses/{analysis_id}/approval")
def approve(
    analysis_id: str,
    request: ApprovalRequest,
    database: Annotated[FactoryDatabase, Depends(get_database)],
):
    try:
        return database.resolve_approval(
            analysis_id,
            request.approved,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@app.post("/analyses/{analysis_id}/report")
def generate_report(
    analysis_id: str,
    database: Annotated[FactoryDatabase, Depends(get_database)],
):
    record = analysis_details(analysis_id, database)
    result = record["result"]

    try:
        return NemotronReasoningService().explain_with_knowledge(
            MonitoringResult.model_validate(
                result["monitoring"]
            ),
            PredictionResult.model_validate(
                result["prediction"]
            ),
            DecisionResult.model_validate(
                result["decision"]
            ),
        )

    except Exception as exc:
        logging.getLogger("uvicorn.error").error(
            "NVIDIA report failed: %s",
            type(exc).__name__,
        )
        raise HTTPException(
            status_code=503,
            detail="NVIDIA knowledge report unavailable",
        ) from exc


@app.get("/digital-twin/export")
def export_digital_twin(
    database: Annotated[FactoryDatabase, Depends(get_database)],
):
    scene = DigitalTwinService(database).generate_scene()

    return Response(
        content=scene,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition":
                'attachment; filename="factory_twin.usda"'
        },
    )
