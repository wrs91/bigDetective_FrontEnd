from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import EvaluationInput, MetaResponse, Rule, RuleCreate, RuleListResponse, RuleUpdate
from app.repository import RuleRepository
from app.rule_engine import evaluate_rules


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Airline Offer Rule Engine",
    description="A lightweight airline new retail offer rule engine with UI and APIs.",
    version="0.1.0",
)
app.state.repository = RuleRepository()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_repository(request: Request) -> RuleRepository:
    return request.app.state.repository


@app.get("/")
def read_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/meta", response_model=MetaResponse)
def get_meta() -> MetaResponse:
    return MetaResponse.sample()


@app.get("/api/rules", response_model=RuleListResponse)
def list_rules(request: Request) -> RuleListResponse:
    rules = get_repository(request).list_rules()
    return RuleListResponse(total=len(rules), items=rules)


@app.get("/api/rules/{rule_id}", response_model=Rule)
def get_rule(rule_id: str, request: Request) -> Rule:
    rule = get_repository(request).get_rule(rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@app.post("/api/rules", response_model=Rule, status_code=201)
def create_rule(payload: RuleCreate, request: Request) -> Rule:
    return get_repository(request).create_rule(payload)


@app.put("/api/rules/{rule_id}", response_model=Rule)
def update_rule(rule_id: str, payload: RuleUpdate, request: Request) -> Rule:
    rule = get_repository(request).update_rule(rule_id, payload)
    if rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@app.delete("/api/rules/{rule_id}", status_code=204)
def delete_rule(rule_id: str, request: Request) -> None:
    deleted = get_repository(request).delete_rule(rule_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Rule not found")


@app.post("/api/evaluate")
def evaluate_offer(payload: EvaluationInput, request: Request) -> dict[str, object]:
    rules = get_repository(request).list_rules()
    return evaluate_rules(payload, rules).model_dump(mode="json")
