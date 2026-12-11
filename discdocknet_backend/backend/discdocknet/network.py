"""STRING API client, MCC hub analysis with NetworkX."""

from __future__ import annotations

import os
from typing import Iterable

import requests

try:
    import networkx as nx
except ImportError:  # pragma: no cover - exercised only when dependency is absent
    nx = None


STRING_URL = "https://string-db.org/api/json/network"


def fetch_string_network(
    identifiers: Iterable[str],
    species: int = 9606,
    required_score: int = 400,
    timeout: float = 15.0,
) -> list[dict]:
    """Fetch a STRING interaction network for the supplied protein identifiers."""
    proteins = [str(identifier).strip() for identifier in identifiers if str(identifier).strip()]
    if not proteins:
        return []
    response = requests.get(
        STRING_URL,
        params={
            "identifiers": "\r".join(proteins),
            "species": species,
            "required_score": required_score,
        },
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()


def string_edges_to_graph(edges: Iterable[dict]):
    """Convert STRING JSON edge records into an undirected NetworkX graph."""
    if nx is None:
        raise RuntimeError("networkx is required for network analysis")
    graph = nx.Graph()
    for edge in edges:
        preferred_a = edge.get("preferredName_A") or edge.get("stringId_A")
        preferred_b = edge.get("preferredName_B") or edge.get("stringId_B")
        if preferred_a and preferred_b:
            graph.add_edge(
                preferred_a,
                preferred_b,
                score=float(edge.get("score", 0)),
            )
    return graph


def mcc_hub_analysis(graph, limit: int | None = None) -> list[dict]:
    """Rank nodes by maximum-clique centrality (MCC) computed from cliques."""
    if nx is None:
        raise RuntimeError("networkx is required for network analysis")
    if graph.number_of_nodes() == 0:
        return []

    clique_membership: dict[str, list[set]] = {node: [] for node in graph.nodes()}
    for clique in nx.find_cliques(graph):
        if len(clique) >= 2:
            for node in clique:
                clique_membership[node].append(set(clique))

    scored = []
    for node, memberships in clique_membership.items():
        mcc = sum((len(clique) - 1) for clique in memberships)
        scored.append({"gene": str(node), "mcc": mcc})
    scored.sort(key=lambda item: (-item["mcc"], item["gene"]))
    return scored if limit is None else scored[: max(0, limit)]
