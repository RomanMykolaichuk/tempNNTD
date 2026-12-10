"""Validated directed multigraph with atomic CRUD and snapshot formats."""
import json
from pathlib import Path
import networkx as nx
from pydantic import BaseModel, ConfigDict
from typing import Literal
from .ontology import Node, Edge, NodeType, Relation, ALLOWED_PAIRS, SCHEMA_VERSION

class GraphDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["0.2"] = SCHEMA_VERSION
    nodes: list[Node]
    edges: list[Edge]

class ResearchGraph:
    def __init__(self):
        self._nodes: dict[str, Node] = {}
        self._edges: dict[str, Edge] = {}

    @property
    def graph(self) -> nx.MultiDiGraph:
        """Detached NetworkX projection; mutating it cannot bypass validation."""
        g = nx.MultiDiGraph(schema_version=SCHEMA_VERSION)
        for n in self._nodes.values():
            g.add_node(n.id, **n.model_dump(mode="json", exclude={"id"}))
        for e in self._edges.values():
            g.add_edge(e.source, e.target, key=e.id,
                       **e.model_dump(mode="json", exclude={"id", "source", "target"}))
        return g

    def _check_edge(self, e: Edge, nodes=None) -> None:
        nodes = self._nodes if nodes is None else nodes
        if e.source not in nodes or e.target not in nodes:
            raise ValueError("Unknown endpoint")
        if (nodes[e.source].kind, nodes[e.target].kind) not in ALLOWED_PAIRS[e.relation]:
            raise ValueError(f"Forbidden endpoints for {e.relation}")
        if e.source == e.target:
            raise ValueError("Self-loops are not allowed in ontology 0.2")

    def add_node(self, node_id: str, kind: NodeType, label: str, **attrs) -> Node:
        n = Node(id=node_id, kind=kind, label=label, **attrs)
        if n.id in self._nodes:
            raise ValueError("Duplicate node ID")
        self._nodes[n.id] = n
        return n

    def add_edge(self, edge_id: str, source: str, target: str, relation: Relation, **attrs) -> Edge:
        e = Edge(id=edge_id, source=source, target=target, relation=relation, **attrs)
        if e.id in self._edges:
            raise ValueError("Duplicate edge ID")
        self._check_edge(e)
        self._edges[e.id] = e
        return e

    def get_node(self, node_id: str) -> Node:
        return self._nodes[node_id]

    def get_edge(self, edge_id: str) -> Edge:
        return self._edges[edge_id]

    def nodes(self) -> tuple[Node, ...]:
        return tuple(self._nodes.values())

    def edges(self) -> tuple[Edge, ...]:
        return tuple(self._edges.values())

    @staticmethod
    def _updated(old, changes):
        if {"id", "version"} & changes.keys():
            raise ValueError("ID and version are managed by the graph")
        return type(old).model_validate(old.model_dump() | changes | {"version": old.version + 1})

    def update_node(self, node_id: str, **changes) -> Node:
        new = self._updated(self.get_node(node_id), changes)
        candidate = self._nodes | {node_id: new}
        for e in self._edges.values():
            if node_id in (e.source, e.target):
                self._check_edge(e, candidate)
        self._nodes[node_id] = new
        return new

    def update_edge(self, edge_id: str, **changes) -> Edge:
        new = self._updated(self.get_edge(edge_id), changes)
        self._check_edge(new)
        self._edges[edge_id] = new
        return new

    def delete_edge(self, edge_id: str) -> None:
        del self._edges[edge_id]

    def delete_node(self, node_id: str, *, cascade: bool = False) -> None:
        self.get_node(node_id)
        incident = [e.id for e in self._edges.values() if node_id in (e.source, e.target)]
        if incident and not cascade:
            raise ValueError("Node has incident edges; explicit cascade required")
        for edge_id in incident:
            self.delete_edge(edge_id)
        del self._nodes[node_id]

    def validate(self) -> None:
        for e in self._edges.values():
            self._check_edge(e)

    def summary(self) -> dict[str, int]:
        return {"nodes": len(self._nodes), "edges": len(self._edges)}

    def document(self) -> GraphDocument:
        return GraphDocument(nodes=sorted(self.nodes(), key=lambda n: n.id),
                             edges=sorted(self.edges(), key=lambda e: e.id))

    @classmethod
    def from_document(cls, document: GraphDocument) -> "ResearchGraph":
        g = cls()
        for n in document.nodes:
            g.add_node(n.id, n.kind, n.label, **n.model_dump(exclude={"id", "kind", "label"}))
        for e in document.edges:
            g.add_edge(e.id, e.source, e.target, e.relation,
                       **e.model_dump(exclude={"id", "source", "target", "relation"}))
        return g

    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(self.document().model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def from_json(cls, path: str | Path) -> "ResearchGraph":
        return cls.from_document(GraphDocument.model_validate_json(Path(path).read_text(encoding="utf-8")))

    def to_graphml(self, path: str | Path) -> None:
        # GraphML supports scalar attributes, not None. Missing optional fields
        # restore their None defaults on import. Explicit IDs preserve parallel edges.
        g = self.graph
        for _, attrs in g.nodes(data=True):
            for key in [k for k, v in attrs.items() if v is None]:
                del attrs[key]
        for _, _, _, attrs in g.edges(keys=True, data=True):
            for key in [k for k, v in attrs.items() if v is None]:
                del attrs[key]
        nx.write_graphml(g, path, encoding="utf-8")

    @classmethod
    def from_graphml(cls, path: str | Path) -> "ResearchGraph":
        # For trusted local files only (NetworkX XML parser).
        g = nx.read_graphml(path, node_type=str, edge_key_type=str, force_multigraph=True)
        if not g.is_directed() or g.graph.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("Expected directed GraphML schema 0.2")
        doc = GraphDocument(nodes=[Node(id=n, **a) for n, a in g.nodes(data=True)],
                            edges=[Edge(id=k, source=s, target=t, **a)
                                   for s, t, k, a in g.edges(keys=True, data=True)])
        return cls.from_document(doc)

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
        ("o1", "p1", Relation.ADDRESSES), ("o1", "t1", Relation.DECOMPOSES),
        ("t1", "m1", Relation.USES), ("x1", "h1", Relation.TESTS),
        ("x1", "m1", Relation.USES), ("x1", "e1", Relation.PRODUCES),
        ("e1", "h1", Relation.SUPPORTS),
    ], 1):
        g.add_edge(f"edge{i}", s, t, r)
    return g
