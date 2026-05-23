# Manufacturing QC Backend

Small FastAPI backend component for the textile/steel QC MVP.

## Run locally

```bash
cd backend
uv sync --extra dev
UV_CACHE_DIR=/tmp/uv-cache uv run uvicorn app.main:app --reload
```

Health checks:

```bash
curl http://127.0.0.1:8000/api/v1/health
curl http://127.0.0.1:8000/api/v1/ready
```

## Test

```bash
UV_CACHE_DIR=/tmp/uv-cache uv run pytest
```
