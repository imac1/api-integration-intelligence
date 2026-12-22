from pathlib import Path
import json
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel, Field
from app.analysis import minor_units, capacity, operations
from app.provider import run_suite
from app.store import save, list_runs, get_run

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="API Integration Intelligence", version="0.1.0")
@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "app/dashboard.html").read_text()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/contracts/analyze")
def analyze(contract: dict):
    try:
        ops = operations(contract)
        return {"operation_count": len(ops), "operations": ops}
    except (ValueError, AttributeError, TypeError) as e:
        raise HTTPException(422, "Invalid or unsupported OpenAPI structure") from e

class Amount(BaseModel):
    amount: Decimal
    currency: str
@app.post("/api/mapping/amount")
def mapping(body: Amount):
    try:
        return {"amount": minor_units(body.amount, body.currency), "currency": body.currency.lower()}
    except ValueError as e:
        raise HTTPException(422, str(e)) from e

class Capacity(BaseModel):
    records: int = Field(ge=0, le=1000000000)
    page_size: int = Field(ge=1, le=100)
    requests_per_second: float = Field(gt=0, le=100)
    window_seconds: int = Field(gt=0)
@app.post("/api/capacity")
def estimate(body: Capacity):
    return capacity(**body.model_dump())

@app.get("/api/findings")
def findings():
    return json.loads((ROOT / "docs/findings.json").read_text())

@app.post("/api/runs")
def run():
    # HTTP dashboard is mock-only, even if a test key exists.
    return save(run_suite("mock"))

@app.get("/api/runs")
def runs():
    return list_runs()

@app.get("/api/runs/{run_id}/report", response_class=PlainTextResponse)
def report(run_id: str):
    data = get_run(run_id)
    if not data:
        raise HTTPException(404, "Run not found")
    lines = ["# Assessment evidence", f"Run: {run_id}", f"Mode: {data['mode']}", f"Created: {data['created_at']}",
             "Mock results are not provider observations." if data["mode"]=="mock" else "Sandbox results are not production proof.",
             "", "| Case | Outcome | HTTP | Request ID |", "|---|---|---|---|"]
    for row in data["results"]:
        lines.append(f"| {row['case']} | {row['outcome']} | {row.get('actual_status','-')} | {row.get('request_id') or '-'} |")
    return "\n".join(lines)
