"""FastAPI service and endpoints."""

from __future__ import annotations

from typing import Any

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .network import fetch_string_network, mcc_hub_analysis, string_edges_to_graph
from .pipeline import run_target_panel
from .scoring import consensus_ranking, ligand_efficiency


app = FastAPI(
    title="DiscDockNet",
    description="Hypothesis-generating molecular docking and network analysis.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LigandEfficiencyRequest(BaseModel):
    binding_affinity_kcal_mol: float
    heavy_atom_count: int = Field(gt=0)


class ConsensusRequest(BaseModel):
    scores_by_target: dict[str, dict[str, float]]


class StringRequest(BaseModel):
    identifiers: list[str]
    species: int = 9606
    required_score: int = Field(default=400, ge=0, le=1000)
    mcc_limit: int | None = Field(default=20, ge=1)


class TargetRequest(BaseModel):
    receptor: str
    center: tuple[float, float, float]
    box_size: tuple[float, float, float] = (20.0, 20.0, 20.0)
    confidence_tag: str = "not provided"
    ligand_heavy_atoms: dict[str, int] = Field(default_factory=dict)


class PipelineRequest(BaseModel):
    ligands: dict[str, str]
    targets: dict[str, TargetRequest]
    exhaustiveness: int = Field(default=8, ge=1)
    seed: int = 0


DISCLAIMER = (
    "Docking scores are model-dependent estimates and do not establish "
    "pharmacological activity. Hypothesis-generating only."
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "disclaimer": DISCLAIMER}


@app.post("/scoring/ligand-efficiency")
def calculate_ligand_efficiency(request: LigandEfficiencyRequest) -> dict[str, Any]:
    return {
        "ligand_efficiency": ligand_efficiency(
            request.binding_affinity_kcal_mol,
            request.heavy_atom_count,
        ),
        "disclaimer": DISCLAIMER,
    }


@app.post("/scoring/consensus")
def calculate_consensus(request: ConsensusRequest) -> dict[str, Any]:
    try:
        return {"result": consensus_ranking(request.scores_by_target), "disclaimer": DISCLAIMER}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/network/string")
def run_string_analysis(request: StringRequest) -> dict[str, Any]:
    try:
        edges = fetch_string_network(
            request.identifiers,
            species=request.species,
            required_score=request.required_score,
        )
        graph = string_edges_to_graph(edges)
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "hubs": mcc_hub_analysis(graph, limit=request.mcc_limit),
        }
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"STRING API request failed: {exc}") from exc


@app.post("/pipeline/run")
def run_pipeline(request: PipelineRequest) -> dict[str, Any]:
    targets = {
        name: {
            "receptor": target.receptor,
            "center": target.center,
            "box_size": target.box_size,
            "confidence_tag": target.confidence_tag,
            "ligand_heavy_atoms": target.ligand_heavy_atoms,
        }
        for name, target in request.targets.items()
    }
    try:
        return run_target_panel(
            ligands=request.ligands,
            targets=targets,
            exhaustiveness=request.exhaustiveness,
            seed=request.seed,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
