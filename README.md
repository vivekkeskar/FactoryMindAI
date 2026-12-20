# FactoryMind AI

### Intelligent Smart Factory Orchestration System

FactoryMind AI is an agentic AI prototype designed to monitor
simulated industrial equipment, identify abnormal operating
conditions, estimate operational risk, and coordinate corrective
actions through specialized agents.

The system combines LangGraph-based orchestration, machine learning,
NVIDIA Nemotron reasoning, retrieval-augmented generation, and
an interactive 3D factory representation.

## Problem Statement

Industrial equipment generates operational data that requires
continuous monitoring and timely interpretation. Traditional
monitoring systems often provide isolated alerts without connecting
anomaly detection, maintenance recommendations, decision-making,
and execution.

FactoryMind AI demonstrates how specialized agents can collaborate
to transform sensor readings into actionable maintenance decisions
while retaining human supervision over critical actions.

## Key Features

- Simulated sensor readings for four industrial machines.
- Four specialized agents connected through LangGraph.
- Threshold-based monitoring and anomaly detection.
- Isolation Forest for identifying unusual sensor patterns.
- Operational risk estimation and maintenance recommendations.
- Human-in-the-loop approval for critical machine actions.
- NVIDIA Nemotron-powered maintenance reports.
- NVIDIA embeddings and ChromaDB-based knowledge retrieval.
- Automatic maintenance knowledge indexing.
- Interactive 3D factory visualization with machine health indicators.
- OpenUSD scene export with sensor and machine metadata.
- Persistent analysis history using SQLite.
- CSV export for operational records.
- URL-based dashboard navigation persistence.
- Optimized 3D mesh rendering and HTTP connection reuse.

## System Architecture

```mermaid
flowchart TD
    UI[Streamlit Dashboard] --> API[FastAPI Backend]
    API --> SIM[Factory Simulator]
    SIM --> MON[Monitoring Agent]
    MON --> PRE[Predictive Intelligence Agent]
    ML[Isolation Forest] --> PRE
    PRE --> DEC[Decision-Making Agent]
    DEC --> EXE[Execution and Orchestration Agent]
    EXE --> DB[(SQLite)]
    API --> DB
    UI --> APPROVAL[Supervisor Approval]
    APPROVAL --> API
    API --> RAG[Maintenance Report Service]
    RAG --> EMB[NVIDIA Embeddings]
    EMB --> CHROMA[(ChromaDB)]
    CHROMA --> RAG
    RAG --> LLM[NVIDIA Nemotron via NIM]
    LLM --> RAG
    API --> USD[OpenUSD Scene Export]
    DB --> USD
    API --> UI
    UI --> TWIN[Interactive 3D Factory]
```

The core agent workflow uses deterministic decision policies
and machine learning. NVIDIA-powered maintenance reports are
generated separately on demand using the completed analysis
and retrieved maintenance knowledge.

## Specialized Agents

| Agent | Responsibility |
|---|---|
| Monitoring Agent | Evaluates sensor readings against configured operating limits and identifies anomalies. |
| Predictive Intelligence Agent | Combines threshold findings and Isolation Forest results to estimate operational risk. |
| Decision-Making Agent | Selects corrective actions using predefined operational policies. |
| Execution and Orchestration Agent | Coordinates simulated actions and enforces supervisor approval requirements. |

## Agent Workflow

```mermaid
flowchart TD
    A[Simulated Sensor Reading] --> B[Monitoring Agent]
    B --> C[Predictive Intelligence Agent]
    C --> D[Decision-Making Agent]
    D --> E[Execution Agent]
    E --> F{Approval Required?}
    F -->|No| G[Complete Routine Action]
    F -->|Yes| H[Pending Supervisor Approval]
    H --> I{Supervisor Decision}
    I -->|Approve| J[Simulate Approved Action]
    I -->|Reject| K[Reject Proposed Action]
    G --> L[Analysis History]
    J --> L
    K --> L
```

The workflow supports four corrective actions:

- Continue operation
- Increase monitoring
- Schedule maintenance
- Stop machine

Critical shutdown and maintenance actions require supervisor
approval. All execution activities are simulated.

## Factory Simulation

The prototype represents four industrial machines.

| Machine ID | Equipment | Production Line |
|---|---|---|
| M-101 | Industrial Motor | Assembly Line A |
| M-102 | Hydraulic Press | Assembly Line A |
| M-103 | Conveyor System | Packaging Line B |
| M-104 | Robotic Arm | Assembly Line B |

Supported operating scenarios:

- Normal operation
- Motor overheating
- High vibration
- Pressure fault
- Machine overload

Each scenario generates temperature, vibration, pressure,
load, motor speed, and timestamp information.

## Machine Learning

The predictive intelligence component uses Isolation Forest
to identify unusual combinations of sensor readings.

The model is trained on 500 simulated normal operating samples.
Its output is combined with threshold-based findings to calculate
an operational risk score between 0 and 100.

The risk score is a heuristic operational indicator, not a
calibrated probability of equipment failure.

## NVIDIA Technology Mapping

| Technology | Role | Implementation Status |
|---|---|---|
| NVIDIA NIM | Hosted model inference | Integrated and tested |
| NVIDIA Nemotron | Context-aware maintenance reasoning | Integrated and tested |
| NVIDIA Embeddings | Semantic representation of maintenance knowledge | Integrated and tested |
| NVIDIA NeMo | Potential agent evaluation and lifecycle tooling | Proposed architecture mapping |
| NVIDIA Omniverse | Potential industrial digital twin visualization | Proposed integration |
| OpenUSD | Portable factory scene representation | Implemented and tested |
| NVIDIA Isaac Sim | Optional physics-based industrial simulation | Future extension |

The application uses NVIDIA-hosted inference rather than
running NVIDIA models on a local GPU.

### Configured Models

- Reasoning: `nvidia/nemotron-3.5-lightning-30b-a3b`
- Embeddings: `nvidia/nemotron-3.5-embed-1b`

Model identifiers can be configured through environment variables.

## Retrieval-Augmented Generation

The maintenance knowledge base contains eight reference documents
covering equipment faults, preventive maintenance, sensor
reliability, and supervisor approval policies.

The report generation process:

1. Builds a retrieval query from agent findings.
2. Generates NVIDIA embeddings for semantic retrieval.
3. Retrieves relevant documents from ChromaDB.
4. Supplies the findings and reference material to Nemotron.
5. Displays a maintenance report with retrieved sources.

The knowledge base is automatically indexed when required.
Report generation does not override the deterministic
decision policy or supervisor approval requirements.

## Digital Twin

The dashboard provides an interactive Plotly-based 3D representation
of the simulated factory.

Users can rotate, zoom, and inspect individual machines.
Machine indicators reflect the latest available monitoring results.

The application also exports a simplified OpenUSD factory scene
containing:

- Factory floor and machine geometry
- Machine identifiers and production lines
- Spatial coordinates
- Machine health attributes and display colors
- Sensor readings and timestamps

The exported scene is intended for interoperability with
OpenUSD-compatible applications.

The browser visualization and exported OpenUSD geometry are
separate representations. Native Omniverse rendering has
not been verified.

## Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python 3.11 |
| Agent orchestration | LangGraph |
| LLM integration | LangChain |
| Model inference | NVIDIA NIM and Nemotron |
| Embeddings | NVIDIA Embeddings |
| Vector database | ChromaDB |
| Machine learning | Scikit-learn |
| Data processing | NumPy, Pandas |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| 3D visualization | Plotly |
| Database | SQLite |
| Digital twin representation | OpenUSD |
| HTTP communication | HTTPX |
| Testing | Pytest |
| Code quality | Ruff |

## Project Structure

```text
FactoryMindAI/
├── app/
│   ├── agents/
│   ├── api/
│   ├── core/
│   ├── digital_twin/
│   ├── knowledge/
│   ├── services/
│   └── simulation/
├── dashboard/
│   ├── api_client.py
│   ├── factory_scene.py
│   └── main.py
├── data/
├── docs/
├── scripts/
├── tests/
├── .streamlit/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.11
- Git
- NVIDIA API key for knowledge-based report generation
- Internet access for NVIDIA-hosted inference

### Create an Environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Alternatively, use Conda:

```bash
conda create -n factorymind python=3.11 -y
conda activate factorymind
pip install -r requirements.txt
```

### Configure Environment Variables

```bash
cp .env.example .env
```

Configure the following values in `.env`:

```env
NVIDIA_API_KEY=your_nvidia_api_key
NVIDIA_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b
NVIDIA_EMBEDDING_MODEL=nvidia/nemotron-3.5-embed-1b
APP_NAME=FactoryMind AI
APP_ENV=development
API_HOST=127.0.0.1
API_PORT=8000
DATABASE_PATH=data/factorymind.db
CHROMA_PATH=data/chroma
FACTORY_API_URL=http://127.0.0.1:8000
```

Do not commit API keys or local environment files.

## Running the Application

Start the backend in the first terminal:

```bash
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

Start the dashboard in a second terminal using the same
Python environment:

```bash
python -m streamlit run dashboard/main.py
```

| Service | URL |
|---|---|
| Dashboard | http://localhost:8501 |
| Backend | http://127.0.0.1:8000 |
| API documentation | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/health |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/machines` | Available machines |
| POST | `/analyses` | Run a factory scenario |
| GET | `/analyses` | Retrieve analysis history |
| GET | `/analyses/{analysis_id}` | Retrieve analysis details |
| POST | `/analyses/{analysis_id}/approval` | Approve or reject an action |
| POST | `/analyses/{analysis_id}/report` | Generate a knowledge-based report |
| GET | `/digital-twin/export` | Export the OpenUSD scene |

### Example Analysis Request

```bash
curl -X POST http://127.0.0.1:8000/analyses \
  -H "Content-Type: application/json" \
  -d '{"machine_id":"M-103","scenario":"high_vibration"}'
```

## Demonstration Workflow

1. Open the dashboard.
2. Select the Conveyor System in Machine Analysis.
3. Run the High Vibration scenario.
4. Review sensor readings and agent findings.
5. Generate the NVIDIA maintenance report.
6. Inspect the retrieved knowledge sources.
7. Approve or reject the proposed simulated shutdown.
8. Inspect the machine status in the Digital Twin.
9. Export the OpenUSD scene and analysis history.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -q
```

Run code quality checks:

```bash
python -m ruff check app dashboard tests
```

### Verified Local Results

| Verification | Result |
|---|---|
| Automated tests | 80 passed |
| Factory scenario checks | 20 passed |
| Ruff checks | Passed |
| NVIDIA inference | Verified |
| NVIDIA embedding retrieval | Verified |
| Automatic knowledge indexing | Verified |
| Supervisor approval and rejection | Verified |
| OpenUSD export | Verified |
| Navigation reload persistence | Verified |
| History CSV export | Verified |

The scenario checks cover four machines across five operating
scenarios.

Automated tests use mocked external inference services where
appropriate. Live NVIDIA integration was verified separately.

## Performance Improvements

The dashboard uses material-based mesh batching to reduce
the number of 3D rendering traces.

Additional improvements include:

- Cached factory scene generation
- Cached machine metadata
- Page-specific API requests
- HTTP connection pooling
- Download operations without unnecessary dashboard reruns

The optimized scene contains 12 rendering traces. A local
measurement recorded approximately 0.1 seconds for scene
generation and 94.08 KB of serialized scene data.

These measurements do not represent a browser FPS benchmark.

## Limitations

- Sensor readings and equipment actions are simulated.
- Machine learning uses synthetic training data.
- Operational risk scores are not validated failure probabilities.
- NVIDIA inference requires network access and valid credentials.
- Native NVIDIA Omniverse and NeMo runtime integrations
  are not implemented.
- OpenUSD export uses simplified geometry.
- Supervisor approval is a prototype workflow without
  production-grade authentication or authorization.
- SQLite and ChromaDB persistence depend on the deployment
  environment.
- The application is not intended to control real industrial
  machinery.

## Future Improvements

- Integration with real industrial IoT data sources.
- Historical time-series analysis and failure forecasting.
- Native Omniverse visualization using exported OpenUSD scenes.
- NeMo-based agent evaluation.
- Role-based access control and approval audit trails.
- Production-grade monitoring and persistent cloud storage.

## Author

Vivek Keskar

Computer Engineering

FactoryMind AI — Technical Assignment Prototype


## Live Deployment

- Frontend: https://factorymind-ai-vivek.streamlit.app
- Backend: https://factorymindai-tbbi.onrender.com
- API documentation: https://factorymindai-tbbi.onrender.com/docs

## NVIDIA Service Resilience

The application uses NVIDIA Nemotron for maintenance reasoning
and NVIDIA embeddings with ChromaDB for knowledge retrieval.

During final integration testing, the hosted NVIDIA embedding
endpoint returned HTTP 400 with a degraded-function error.

When retrieval is unavailable, the application generates a
Nemotron report using agent findings only. The dashboard
displays a warning, and no retrieved references are claimed.
The original RAG pipeline remains configured and resumes
when the embedding service becomes available.

Human approval requirements remain unchanged.

Validation:
- 80 automated tests passed.
- 11 knowledge retrieval and reasoning tests passed.
- 3 new fallback tests passed.
- Ruff checks passed.
- Live Nemotron fallback report verified locally.

## API Protection

Protected API endpoints require a shared token in production.
The dashboard sends the token using the X-Factory-Token header.

Health checks and API documentation remain public.
Deployment secrets are stored outside version control.

Six API protection tests passed.
Individual user authentication and public dashboard
rate limiting are outside the current prototype scope.
