"""Versioned, provisional research ontology; structural validity only."""
from enum import StrEnum
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

SCHEMA_VERSION = "0.2"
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

# Explicit directed source/target pairs, independent of completeness rules.
_PAIR_CODES = {
    "DECOMPOSES": "OT TT",
    "ADDRESSES": "OP OQ TQ TP RT RU",
    "USES": "TM XM XD MD",
    "TESTS": "XH",
    "SUPPORTS": "EK EH",
    "REFUTES": "EK EH",
    "PRODUCES": "XE XR",
    "DEPENDS_ON": "TT XT MM XX",
    "DERIVED_FROM": "ED EX EL RE RX RD",
    "VALIDATES": "XM XK",
    "CONSTRAINS": "CT CM CX CD",
    "CITES": "KL ML DL EL RL",
    "CONTRADICTS": "KK",
    "REVISES": "HH KK MM",
}
ALLOWED_PAIRS = {Relation(r): frozenset((NodeType(p[0]), NodeType(p[1]))
                 for p in pairs.split()) for r, pairs in _PAIR_CODES.items()}

class Status(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    REVISED = "revised"
    ARCHIVED = "archived"

class Provenance(StrEnum):
    RESEARCHER = "researcher"
    EXPERT = "expert"
    ALGORITHM = "algorithm"
    LLM = "llm"
    SYNTHETIC = "synthetic"

Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=512)]
Score = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]

class Attributes(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: Identifier
    description: str = ""
    status: Status = Status.DRAFT
    completion: Score | None = None
    justification: Score | None = None
    uncertainty: Score | None = None
    importance: Score | None = None
    provenance: Provenance = Provenance.SYNTHETIC
    source_ref: str | None = None
    version: int = Field(default=1, ge=1, strict=True)
    reviewed: bool = Field(default=False, strict=True)
    review_ref: str | None = None

class Node(Attributes):
    kind: NodeType
    label: Label

class Edge(Attributes):
    source: Identifier
    target: Identifier
    relation: Relation
