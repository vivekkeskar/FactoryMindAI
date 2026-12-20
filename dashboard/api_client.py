import os

import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv(
    "FACTORY_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


API_TOKEN = os.getenv("FACTORY_API_TOKEN", "").strip()

CLIENT = httpx.Client(
    headers={"X-Factory-Token": API_TOKEN} if API_TOKEN else {},
    timeout=120.0,
    limits=httpx.Limits(
        max_connections=10,
        max_keepalive_connections=5,
    ),
)


def request(method: str, endpoint: str, **kwargs):
    response = CLIENT.request(
        method,
        f"{API_URL}{endpoint}",
        timeout=120.0,
        **kwargs,
    )

    response.raise_for_status()
    return response.json()


def get_health():
    return request("GET", "/health")


def get_machines():
    return request("GET", "/machines")


def get_history():
    return request("GET", "/analyses")


def run_analysis(machine_id: str, scenario: str):
    return request(
        "POST",
        "/analyses",
        json={
            "machine_id": machine_id,
            "scenario": scenario,
        },
    )


def resolve_approval(analysis_id: str, approved: bool):
    return request(
        "POST",
        f"/analyses/{analysis_id}/approval",
        json={"approved": approved},
    )


def generate_report(analysis_id: str):
    return request(
        "POST",
        f"/analyses/{analysis_id}/report",
    )


def download_digital_twin():
    response = CLIENT.get(
        f"{API_URL}/digital-twin/export",
        timeout=30.0,
    )

    response.raise_for_status()
    return response.content
