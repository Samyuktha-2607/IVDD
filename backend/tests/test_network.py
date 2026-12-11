import networkx as nx

from discdocknet.network import mcc_hub_analysis, string_edges_to_graph


def test_string_edges_build_undirected_graph():
    graph = string_edges_to_graph(
        [{"preferredName_A": "A", "preferredName_B": "B", "score": 900}]
    )
    assert graph.number_of_nodes() == 2
    assert graph.number_of_edges() == 1


def test_mcc_hub_analysis_returns_ranked_nodes():
    graph = nx.Graph()
    graph.add_edges_from([("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")])
    hubs = mcc_hub_analysis(graph)
    assert hubs
    assert hubs[0]["gene"] in {"A", "B", "C"}
