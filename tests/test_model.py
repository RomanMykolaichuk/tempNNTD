import pytest
from nntd_lab.model import ResearchGraph, NodeType, Relation, demo_graph

def test_demo():
    assert demo_graph().summary() == {"nodes": 7, "edges": 7}

def test_parallel_edges():
    g = demo_graph()
    g.add_edge("parallel", "e1", "h1", Relation.SUPPORTS)
    assert g.graph.number_of_edges("e1", "h1") == 2

def test_unknown_endpoint():
    g = demo_graph()
    with pytest.raises(ValueError, match="Unknown endpoint"):
        g.add_edge("bad", "unknown", "h1", Relation.SUPPORTS)
    assert g.summary() == {"nodes": 7, "edges": 7}

def test_duplicate_ids():
    g = demo_graph()
    with pytest.raises(ValueError):
        g.add_node("p1", NodeType.PROBLEM, "duplicate")
    with pytest.raises(ValueError):
        g.add_edge("edge1", "x1", "h1", Relation.TESTS)

def test_invalid_type():
    g = ResearchGraph()
    with pytest.raises(ValueError):
        g.add_node("bad", "UNKNOWN", "bad")
    assert g.summary() == {"nodes": 0, "edges": 0}

def test_synthetic_not_reviewed():
    g = demo_graph()
    assert all(not d["reviewed"] and d["provenance"] == "synthetic"
               for _, d in g.graph.nodes(data=True))
