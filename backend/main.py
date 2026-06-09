from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import (
    IssueRequest,
    IssueResponse,
    RunDetail,
    RunListResponse,
    RunSummary,
)
import services

app = FastAPI(title="Factory Dashboard", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/status")
def status() -> dict:
    return {"api": "online", "version": "0.1.0"}


@app.get("/api/runs", response_model=RunListResponse)
def get_runs() -> RunListResponse:
    run_dicts = services.list_runs()
    runs = [RunSummary(**r) for r in run_dicts]
    return RunListResponse(runs=runs)


@app.get("/api/runs/{run_id}", response_model=RunDetail)
def get_run(run_id: str) -> RunDetail:
    detail = services.get_run_detail(run_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunDetail(**detail)


@app.post("/api/issues", response_model=IssueResponse, status_code=201)
def create_issue(body: IssueRequest) -> IssueResponse:
    file_path = services.write_issue(
        title=body.title,
        description=body.description,
        risk=body.risk,
        out_of_scope=body.out_of_scope or "",
    )
    return IssueResponse(file_path=file_path)
