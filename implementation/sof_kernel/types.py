"""Core SOF v1 data types adhering to Chapters 1–5 and Chapter 9 §9.2–9.4."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Tuple


class ConformanceViolation(Exception):
    """Raised when an operation violates an SOF conformance predicate (Ch 8)."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")


@dataclass(frozen=True)
class OID:
    """Immutable, injective Ontological Identity I(e) (Axioms 2–3, V-I5)."""

    value: str

    def __post_init__(self) -> None:
        if not self.value or not self.value.strip():
            raise ConformanceViolation("Conf_E", "OID must be a non-empty string.")


class EntityClass(str, Enum):
    """Entity classifications (Defs 1.34–1.37)."""

    ATOMIC = "ATOMIC"
    COMPOSITE = "COMPOSITE"
    EMERGENT = "EMERGENT"
    ABSTRACT = "ABSTRACT"


@dataclass(frozen=True)
class Entity:
    """Primitive ontological Entity (Def 1.1) with OID != PK != App-ID separation (Ch 9 §9.2)."""

    oid: OID
    entity_class: EntityClass = EntityClass.ATOMIC
    storage_pk: int = 0
    app_ids: FrozenSet[str] = field(default_factory=frozenset)
    emergent_basis: FrozenSet[OID] = field(default_factory=frozenset)
    created_at: int = 0


class ScopeKind(str, Enum):
    """Six canonical SOF Scope kinds (Ch 3 §3.4)."""

    DOMAIN = "DOMAIN"
    TEMPORAL = "TEMPORAL"
    INSTITUTIONAL = "INSTITUTIONAL"
    EPISTEMIC = "EPISTEMIC"
    OPERATIONAL = "OPERATIONAL"
    COMPOSITE = "COMPOSITE"


class ScopeMode(str, Enum):
    """Scope evaluation modes (Ch 3 §3.4)."""

    STRICT = "STRICT"
    PARTIAL = "PARTIAL"
    OPEN_REFERENCE = "OPEN_REFERENCE"


@dataclass(frozen=True)
class Scope:
    """Evaluation Scope S in script-S (Def 1.5, Ch 3 §3.4)."""

    scope_id: str
    kind: ScopeKind
    mode: ScopeMode = ScopeMode.STRICT
    time_window: Tuple[int, Optional[int]] = (0, None)  # T_S subseteq T
    accessible_oids: Optional[FrozenSet[OID]] = None  # D_S (necessary, not sufficient)
    existence_predicate: Optional[Callable[[OID, int], bool]] = None  # Ex_S


@dataclass(frozen=True)
class BindingSignature:
    """Binding signature sigma(b): roles, cardinalities, required & allowed property keys."""

    name: str
    roles: FrozenSet[str]
    cardinalities: Dict[str, Tuple[int, Optional[int]]] = field(default_factory=dict)
    required_keys: FrozenSet[str] = field(default_factory=frozenset)
    allowed_keys: FrozenSet[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class Binding:
    """Primitive ontological Binding (Def 1.2). Does NOT possess Ontological Identity."""

    binding_id: str  # Storage/reference handle only, NOT an OID
    signature_name: str
    role_assignments: Dict[str, FrozenSet[OID]]  # alpha_b: Roles(sigma) -> P(E)
    properties: Dict[str, Any] = field(default_factory=dict)  # pi_b
    scopes: FrozenSet[str] = field(default_factory=frozenset)  # Sc(b) subseteq script-S
    valid_from: int = 0  # Delta_B(b, S) lower bound
    valid_until: Optional[int] = None  # Delta_B(b, S) upper bound (None = active)
    source_authority: str = "SYSTEM"

    def participants(self) -> FrozenSet[OID]:
        """Part(b) = union_{r in Roles} alpha_b(r)."""
        result: set[OID] = set()
        for oids in self.role_assignments.values():
            result.update(oids)
        return frozenset(result)

    def is_valid_at(self, scope_id: str, t: int) -> bool:
        """Evaluates Delta_B(b, S) at time t."""
        if scope_id not in self.scopes:
            return False
        if t < self.valid_from:
            return False
        if self.valid_until is not None and t >= self.valid_until:
            return False
        return True


@dataclass(frozen=True)
class PerceivedReferent:
    """Quarantined non-existent referent (Ch 3 §3.7, Audit C-7). Never promoted to E."""

    perceiver_oid: OID
    binding_id: str
    label: str
    scope_id: str
    recorded_at: int
    source_note: str = ""


@dataclass(frozen=True)
class ProposedTransition:
    """Unvalidated transition proposal tau entering the Morphism Gate (Ch 4 §4.1, Ch 9 §9.7)."""

    proposal_id: str
    timestamp: int
    add_entities: Tuple[Entity, ...] = ()
    retire_entity_oids: Tuple[OID, ...] = ()
    update_app_ids: Tuple[Tuple[OID, FrozenSet[str]], ...] = ()
    add_bindings: Tuple[Binding, ...] = ()
    terminate_binding_ids: Tuple[str, ...] = ()
    add_perceived_referents: Tuple[PerceivedReferent, ...] = ()
    source_actor: str = "system"
    reason: str = ""


@dataclass(frozen=True)
class MorphismEvent:
    """Immutable recorded trace of a validated Morphism M_t: O_t -> O_{t+1} (Audit M-14)."""

    event_index: int
    proposal: ProposedTransition
    accepted: bool
    rejection_code: Optional[str] = None
    rejection_reason: Optional[str] = None
    state_hash_after: str = ""


class JudgementOutcome(str, Enum):
    """Six mutually exclusive epistemic outcomes J (Def 5.10, Def 5.12, Theorem 5.4)."""

    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"
    INSUFFICIENT = "INSUFFICIENT"
    CONFLICTED = "CONFLICTED"
    UNSCOPED = "UNSCOPED"


@dataclass(frozen=True)
class Proposition:
    """Decidable proposition P judged at (e, S, t, Phi) (Def 5.10–5.11)."""

    prop_id: str
    predicate_key: str  # e.g., "auth_method", "allow_rate_limit_bypass", "depends_on"
    expected_value: Any
    target_oid: OID
    scope_id: Optional[str]  # None or ambiguous triggers UNSCOPED
    require_singular_scope: bool = True


@dataclass(frozen=True)
class GroundAtom:
    """Evidence atom extracted from context kappa(e, S, t)."""

    binding_id: str
    scope_id: str
    key: str
    value: Any
    source_authority: str
    timestamp: int
    admissible: bool
    inadmissible_reason: Optional[str] = None
    polarity: str = "NEUTRAL"  # "SUPPORT" | "CONTRADICT" | "NEUTRAL"


@dataclass(frozen=True)
class ProvenanceNode:
    """Complete derivation record Prov (Prop 5.7)."""

    proposition_id: str
    target_oid: OID
    scope_id: Optional[str]
    timestamp: int
    phi_name: str
    outcome: JudgementOutcome
    supporting: Tuple[GroundAtom, ...]
    contradicting: Tuple[GroundAtom, ...]
    inadmissible: Tuple[GroundAtom, ...]
    conflict_policy_applied: Optional[str] = None
    notes: Tuple[str, ...] = ()


@dataclass(frozen=True)
class JudgementResult:
    """Output of J(P, e, S, t, Phi) with complete provenance."""

    outcome: JudgementOutcome
    provenance: ProvenanceNode
    resolved_under_conflict: bool = False
