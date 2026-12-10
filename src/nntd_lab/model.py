"""S1 smoke-test graph. Full ontology and validation belong to S2–S3."""
from enum import StrEnum
import networkx as nx

class NodeType(StrEnum):
    PROBLEM = "P"
    QUESTION = "Q"
    OBJECTIVE = "O"
    TASK = "T"
    HYPOTHESIS = "H"
    CLAIM = "K"
    METHOD = "M"
    DATA = "D"
    EXPERIMENT = "X"
    EVIDENCE = "E"
    RESULT = "R"
    SOURCE = "L"
    CONSTRAINT = "C"
    OPEN_QUESTION = "U"

class Relation(StrEnum):
    DECOMPOSES = "DECOMPOSES"
    ADDRESSES = "ADDRESSES"
    USES = "USES"
    TESTS = "TESTS"
    SUPPORTS = "SUPPORTS"
    REFUTES = "REFUTES"
    PRODUCES = "PRODUCES"
    DEPENDS_ON = "DEPENDS_ON"
    DERIVED_FROM = "DERIVED_FROM"
    VALIDATES = "VALIDATES"
    CONSTRAINS = "CONSTRAINS"
    CITES = "CITES"
    CONTRADICTS = "CONTRADICTS"
    REVISES = "REVISES"

class ResearchGraph:
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self._edge_ids: set[str] = set()

    def add_node(self, node_id: str, kind: NodeType, label: str) -> None:
        if not node_id.strip() or not label.strip():
            raise ValueError("Empty node ID or label")
        if node_id in self.graph:
            raise ValueError("Duplicate node ID")
        self.graph.add_node(node_id, kind=NodeType(kind).value, label=label,
                            provenance="synthetic", reviewed=False)

    def add_edge(self, edge_id: str, source: str, target: str, relation: Relation) -> None:
        if not edge_id.strip() or edge_id in self._edge_ids:
            raise ValueError("Empty or duplicate edge ID")
        if source not in self.graph or target not in self.graph:
            raise ValueError("Unknown endpoint")
        kind = Relation(relation).value
        self.graph.add_edge(source, target, key=edge_id, relation=kind,
                            provenance="synthetic", reviewed=False)
        self._edge_ids.add(edge_id)

    def summary(self) -> dict[str, int]:
        return {"nodes": self.graph.number_of_nodes(),
                "edges": self.graph.number_of_edges()}

def demo_graph() -> ResearchGraph:
    g = ResearchGraph()
    for node_id, kind, label in [
        ("p1", NodeType.PROBLEM, "Низька простежуваність"),
        ("o1", NodeType.OBJECTIVE, "Формалізувати дослідження"),
        ("t1", NodeType.TASK, "Побудувати модель"),
        ("m1", NodeType.METHOD, "Графове моделювання"),
        ("h1", NodeType.HYPOTHESIS, "Зв'язки підвищують простежуваність"),
        ("x1", NodeType.EXPERIMENT, "Синтетичний тест"),
        ("e1", NodeType.EVIDENCE, "Демонстраційне спостереження"),
    ]:
        g.add_node(node_id, kind, label)
    for i, (s, t, r) in enumerate([
        ("o1", "p1", Relation.ADDRESSES),
        ("o1", "t1", Relation.DECOMPOSES),
        ("t1", "m1", Relation.USES),
        ("x1", "h1", Relation.TESTS),
        ("x1", "m1", Relation.USES),
        ("x1", "e1", Relation.PRODUCES),
        ("e1", "h1", Relation.SUPPORTS),
    ], 1):
        g.add_edge(f"edge{i}", s, t, r)
    return g
