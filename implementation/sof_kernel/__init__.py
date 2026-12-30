"""SOF Minimal Semantic Kernel — Reference Implementation (Volume I, Chapters 1–9)."""

from .types import (
    OID,
    Entity,
    EntityClass,
    BindingSignature,
    Binding,
    Scope,
    ScopeKind,
    ScopeMode,
    PerceivedReferent,
    ProposedTransition,
    MorphismEvent,
    JudgementOutcome,
    Proposition,
    GroundAtom,
    ProvenanceNode,
    JudgementResult,
    ConformanceViolation,
)
from .kernel import SOFKernel, ReadOnlyStateView
from .interpretation import PhiParameters, PhiFactory, evaluate_judgement
from .conformance import verify_all_conformance, ConformanceReport
from .storage import SQLiteSOFStore
from .sdk import SOF, GateBlockedError
from .mcp_server import SOFMCPServer

__all__ = [
    "OID",
    "Entity",
    "EntityClass",
    "BindingSignature",
    "Binding",
    "Scope",
    "ScopeKind",
    "ScopeMode",
    "PerceivedReferent",
    "ProposedTransition",
    "MorphismEvent",
    "JudgementOutcome",
    "Proposition",
    "GroundAtom",
    "ProvenanceNode",
    "JudgementResult",
    "ConformanceViolation",
    "SOFKernel",
    "ReadOnlyStateView",
    "PhiParameters",
    "PhiFactory",
    "evaluate_judgement",
    "verify_all_conformance",
    "ConformanceReport",
    "SQLiteSOFStore",
    "SOF",
    "GateBlockedError",
    "SOFMCPServer",
]
