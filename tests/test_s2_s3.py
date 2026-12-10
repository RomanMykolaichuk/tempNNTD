import json
import pytest
from pydantic import ValidationError
from nntd_lab.ontology import ALLOWED_PAIRS, Relation, Node, NodeType
from nntd_lab.model import ResearchGraph, demo_graph
from nntd_lab.examples import CASES, example

def test_all_relations_have_pairs():
    assert set(ALLOWED_PAIRS) == set(Relation)
    assert len(NodeType) == 14

@pytest.mark.parametrize("relation,pair", [(r,p) for r,ps in ALLOWED_PAIRS.items() for p in sorted(ps)])
def test_allowed_matrix(relation, pair):
    g = ResearchGraph()
    g.add_node("a", pair[0], "A")
    g.add_node("b", pair[1], "B")
    g.add_edge("e", "a", "b", relation)
    g.validate()

@pytest.mark.parametrize("score", [-0.01, 1.01, float("nan"), float("inf")])
def test_scores(score):
    with pytest.raises(ValidationError):
        Node(id="n",kind="P",label="P",completion=score)

def test_null_is_not_zero():
    n = Node(id="n",kind="P",label="P",completion=0)
    assert n.completion == 0 and n.uncertainty is None

def test_forbidden_edge_is_atomic():
    g = demo_graph()
    with pytest.raises(ValueError, match="Forbidden"):
        g.add_edge("bad","p1","o1","TESTS")
    assert g.summary() == {"nodes":7,"edges":7}

def test_self_loop():
    g = demo_graph()
    with pytest.raises(ValueError, match="Self-loops"):
        g.add_edge("bad","t1","t1","DEPENDS_ON")

def test_node_update_and_rollback():
    g = demo_graph()
    n = g.update_node("p1", label="New", uncertainty=.25)
    assert n.version == 2 and n.uncertainty == .25
    with pytest.raises(ValueError):
        g.update_node("p1", kind="D")
    assert g.get_node("p1") == n

def test_edge_update_and_rollback():
    g = demo_graph()
    e = g.update_edge("edge7", relation="REFUTES")
    assert e.version == 2
    with pytest.raises(ValueError):
        g.update_edge("edge7", target="p1")
    assert g.get_edge("edge7") == e

def test_no_id_or_version_changes():
    g = demo_graph()
    with pytest.raises(ValueError):
        g.update_node("p1", id="other")
    with pytest.raises(ValueError):
        g.update_edge("edge1", version=99)

def test_delete_and_cascade():
    g = demo_graph()
    with pytest.raises(ValueError):
        g.delete_node("h1")
    assert g.summary() == {"nodes":7,"edges":7}
    g.delete_node("h1", cascade=True)
    assert g.summary() == {"nodes":6,"edges":5}
    g.delete_edge("edge1")
    assert g.summary()["edges"] == 4
    g.validate()

def test_projection_is_detached():
    g = demo_graph()
    g.graph.remove_node("p1")
    assert g.summary()["nodes"] == 7

@pytest.mark.parametrize("case", sorted(CASES))
@pytest.mark.parametrize("format", ["json","graphml"])
def test_round_trip(case, format, tmp_path):
    g = example(case)
    g.update_node("e", description="Український текст", uncertainty=0, reviewed=False)
    g.add_edge("parallel","e","h","SUPPORTS",completion=.5)
    path = tmp_path / ("graph."+format)
    getattr(g,"to_"+format)(path)
    restored = getattr(ResearchGraph,"from_"+format)(path)
    assert restored.document() == g.document()
    assert restored.graph.number_of_edges("e","h") == 2
    assert restored.summary() == {"nodes":14,"edges":19}

def test_duplicate_import(tmp_path):
    path = tmp_path / "bad.json"
    doc = demo_graph().document().model_dump(mode="json")
    doc["nodes"].append(doc["nodes"][0])
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="Duplicate"):
        ResearchGraph.from_json(path)

def test_schema_version(tmp_path):
    path = tmp_path / "bad.json"
    doc = demo_graph().document().model_dump(mode="json")
    doc["schema_version"] = "99"
    path.write_text(json.dumps(doc))
    with pytest.raises(ValidationError):
        ResearchGraph.from_json(path)
