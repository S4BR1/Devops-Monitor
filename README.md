# DevOps Monitoring Dashboard

A FastAPI backend + Streamlit frontend for monitoring system metrics and server health.

## Setup

```bash
cd devops-monitor
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

## Run the API

```bash
uvicorn api.main:app --reload --port 8000
```

## Run the Dashboard

```bash
streamlit run dashboard/app.py
```

## Run the tests

```bash
pytest tests/ -v
# With coverage
pytest tests/ -v --cov=api --cov-report=term-missing
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `API_KEY` | `dev-secret-key` | API key required for write endpoints |
| `API_BASE` | `http://localhost:8000` | Backend URL used by the dashboard |

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | public | Health check |
| GET | `/metrics` | public | System metrics snapshot |
| WS | `/ws/metrics` | public | Live metrics stream (1 frame/sec) |
| POST | `/servers` | API key | Register a server |
| GET | `/servers` | public | List servers (optional `?status=UP`) |
| GET | `/servers/{id}` | public | Get one server |
| DELETE | `/servers/{id}` | API key | Remove a server |
| POST | `/servers/{id}/check` | public | Trigger immediate health check |
