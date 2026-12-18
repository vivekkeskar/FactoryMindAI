import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from app.agents.execution import ExecutionAgent
from app.core.agent_models import DecisionResult
from app.core.config import BASE_DIR


class FactoryDatabase:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(
            path or os.getenv(
                "DATABASE_PATH", "data/factorymind.db"
            )
        )

        if not self.path.is_absolute():
            self.path = BASE_DIR / self.path

        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(
            str(self.path), timeout=10
        )
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with closing(self.connect()) as connection, connection:
            connection.execute("""
                    CREATE TABLE IF NOT EXISTS analyses (
                        id TEXT PRIMARY KEY,
                        machine_id TEXT NOT NULL,
                        scenario TEXT NOT NULL,
                        payload TEXT NOT NULL,
                        execution_status TEXT NOT NULL,
                        created_at TEXT NOT NULL
                            DEFAULT CURRENT_TIMESTAMP,
                        updated_at TEXT NOT NULL
                            DEFAULT CURRENT_TIMESTAMP
                    )
                """)

    def save_analysis(
        self,
        scenario: str,
        result: dict,
    ) -> dict:

        analysis_id = uuid4().hex

        payload = {
            key: result[key].model_dump(mode="json")
            for key in (
                "reading",
                "monitoring",
                "prediction",
                "decision",
                "execution",
            )
        }

        with closing(self.connect()) as connection, connection:
            connection.execute(
                """
                    INSERT INTO analyses (
                        id, machine_id, scenario,
                        payload, execution_status
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                (
                    analysis_id,
                    payload["reading"]["machine_id"],
                    scenario,
                    json.dumps(payload),
                    payload["execution"]["status"],
                ),
            )

        return self.get_analysis(analysis_id)

    @staticmethod
    def decode(row) -> dict:
        record = dict(row)
        record["result"] = json.loads(
            record.pop("payload")
        )
        return record

    def get_analysis(self, analysis_id: str) -> dict:
        with closing(self.connect()) as connection:
            row = connection.execute(
                "SELECT * FROM analyses WHERE id = ?",
                (analysis_id,),
            ).fetchone()

        if row is None:
            raise KeyError("Analysis not found")

        return self.decode(row)

    def list_analyses(self, limit: int = 50) -> list[dict]:
        if not 1 <= limit <= 100:
            raise ValueError("Invalid history limit")

        with closing(self.connect()) as connection:
            rows = connection.execute(
                """
                SELECT * FROM analyses
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [self.decode(row) for row in rows]

    def resolve_approval(
        self,
        analysis_id: str,
        approved: bool,
    ) -> dict:

        record = self.get_analysis(analysis_id)

        if record["execution_status"] != "pending_approval":
            raise ValueError("Analysis is not awaiting approval")

        payload = record["result"]

        decision = DecisionResult.model_validate(
            payload["decision"]
        )

        execution = ExecutionAgent().execute(
            decision,
            approved=approved,
        )

        payload["execution"] = execution.model_dump(
            mode="json"
        )

        with closing(self.connect()) as connection, connection:
            cursor = connection.execute(
                """
                    UPDATE analyses
                    SET payload = ?,
                        execution_status = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    AND execution_status = 'pending_approval'
                    """,
                (
                    json.dumps(payload),
                    execution.status,
                    analysis_id,
                ),
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Approval already resolved"
                )

        return self.get_analysis(analysis_id)
