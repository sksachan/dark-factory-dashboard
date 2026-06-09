# factory-dashboard

FastAPI + React/Vite SaaS starter.

## Stack
- **Backend**: FastAPI, uvicorn
- **Frontend**: React + Vite
- **Tests**: pytest (backend), vitest (frontend)

## Quick Start

```bash
# Backend
cd backend && pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend && npm install && npm run dev

# Tests
pytest tests/
```

## Endpoints
- `GET /health` — health check
- `GET /docs` — OpenAPI docs
