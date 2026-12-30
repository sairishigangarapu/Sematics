"""Ergonomic Developer SDK for SOF (Phase 1: SOF facade + @sof.gate decorator)."""

from __future__ import annotations

import functools
import inspect
import time
import uuid
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, TypeVar

from .conformance import ConformanceReport, verify_all_conformance
from .ingest import ClaimExtractor, IngestResult
from .interpretation import DEFAULT_AUTHORITY_RANK, PhiFactory, PhiParameters, evaluate_judgement
from .storage import SQLiteSOFStore
from .types import (
    OID,
    Binding,
    BindingSignature,
    Entity,
    EntityClass,
    JudgementOutcome,
    JudgementResult,
    MorphismEvent,
    PerceivedReferent,
    ProposedTransition,
    Proposition,
    Scope,
    ScopeKind,
    ScopeMode,
)

F = TypeVar("F", bound=Callable[..., Any])


class GateBlockedError(PermissionError):
    """Raised by @sof.gate when an agent tool call violates SOF invariants or compliance policy."""

    def __init__(self, code: str, message: str, provenance: Optional[Any] = None) -> None:
        self.code = code
        self.message = message
        self.provenance = provenance
        super().__init__(f"[{code}] {message}")


class SOF:
    """
    Developer-facing facade over SQLiteSOFStore + SOFKernel + PhiFactory.
    Hides mathematical notation behind clean primitives:
      sof.scope(...), sof.schema(...), sof.register_entity(...),
      sof.post_binding(...), sof.judge(...), @sof.gate(...), sof.audit().
    """

    def __init__(self, db_path: str = ":memory:", auto_default_scopes: bool = True) -> None:
        self._store = SQLiteSOFStore(db_path=db_path)
        self._fail_closed_scopes: set[str] = {"S_Prod", "S_Compliance"}
        self._min_authority: Dict[str, int] = {
            "S_Prod": 60,
            "S_Compliance": 80,
            "S_Staging": 40,
            "S_Draft": 0,
        }
        self._clock: int = max(self._store.kernel.current_time, 0)

        if auto_default_scopes:
            for sid, kind, mode in [
                ("S_Prod", ScopeKind.OPERATIONAL, ScopeMode.STRICT),
                ("S_Staging", ScopeKind.OPERATIONAL, ScopeMode.STRICT),
                ("S_Draft", ScopeKind.EPISTEMIC, ScopeMode.OPEN_REFERENCE),
                ("S_Compliance", ScopeKind.INSTITUTIONAL, ScopeMode.STRICT),
            ]:
                if self._store.kernel.read_only_view().get_scope(sid) is None:
                    self._store.register_scope(Scope(scope_id=sid, kind=kind, mode=mode))
            if "PolicyAssertion" not in self._store.kernel._signatures:
                self.schema(
                    "PolicyAssertion",
                    roles=["subject", "source"],
                    cardinalities={"subject": (1, 1), "source": (0, 1)},
                    required=[],
                    allowed=[],  # empty allowed_keys = open property bag for generic policy assertions
                )

    @property
    def kernel(self):
        return self._store.kernel

    def _next_tick(self, timestamp: Optional[int] = None) -> int:
        if timestamp is not None:
            self._clock = max(self._clock, timestamp)
            return timestamp
        self._clock += 1
        return self._clock

    def _build_phi(self) -> PhiParameters:
        return PhiFactory.build(
            name="Phi_SDK_v1",
            fail_closed_scopes=tuple(sorted(self._fail_closed_scopes)),
            min_authority_by_scope=dict(self._min_authority),
        )

    def _resolve_label_to_oid(self, label_or_oid: str) -> Optional[OID]:
        view = self.kernel.read_only_view()
        direct = OID(label_or_oid)
        if view.has_active_entity(direct):
            return direct
        for oid in view.active_entities():
            ent = view.get_entity(oid)
            if ent is not None and label_or_oid in ent.app_ids:
                return oid
        return None

    # --- 1. Configuration Primitives ---

    def scope(
        self,
        scope_id: str,
        kind: ScopeKind = ScopeKind.OPERATIONAL,
        mode: ScopeMode = ScopeMode.STRICT,
        fail_closed: bool = True,
        min_authority: str = "MERGED_PR",
    ) -> None:
        self._store.register_scope(Scope(scope_id=scope_id, kind=kind, mode=mode))
        if fail_closed:
            self._fail_closed_scopes.add(scope_id)
        else:
            self._fail_closed_scopes.discard(scope_id)
        self._min_authority[scope_id] = DEFAULT_AUTHORITY_RANK.get(min_authority, 0)

    def schema(
        self,
        name: str,
        roles: Sequence[str],
        required: Sequence[str] = (),
        allowed: Sequence[str] = (),
        cardinalities: Optional[Dict[str, Tuple[int, Optional[int]]]] = None,
    ) -> None:
        sig = BindingSignature(
            name=name,
            roles=frozenset(roles),
            cardinalities=cardinalities or {},
            required_keys=frozenset(required),
            allowed_keys=frozenset(allowed),
        )
        self._store.register_signature(sig)

    # --- 2. Gated Entity & Binding Operations ---

    def register_entity(
        self,
        label: str,
        oid: Optional[str] = None,
        entity_class: EntityClass = EntityClass.ATOMIC,
        emergent_basis: Sequence[str] = (),
        actor: str = "system",
    ) -> MorphismEvent:
        existing = self._resolve_label_to_oid(label)
        if existing is not None and oid is None:
            # Already registered; return a rejected duplicate proposal cleanly
            oid_obj = existing
        else:
            oid_obj = OID(oid or f"oid:{label}")
        basis_oids = frozenset(self._resolve_label_to_oid(b) or OID(b) for b in emergent_basis)
        ent = Entity(
            oid=oid_obj,
            entity_class=entity_class,
            app_ids=frozenset({label}),
            emergent_basis=basis_oids,
        )
        return self._store.commit_proposal(
            ProposedTransition(
                proposal_id=f"ent_{uuid.uuid4().hex[:8]}",
                timestamp=self._next_tick(),
                add_entities=(ent,),
                source_actor=actor,
                reason=f"Register entity {label}",
            )
        )

    def post_binding(
        self,
        signature: str,
        roles: Dict[str, Sequence[str]],
        properties: Dict[str, Any],
        scope: str,
        authority: str = "MERGED_PR",
        actor: str = "agent",
        quarantine_unknown: bool = True,
        timestamp: Optional[int] = None,
    ) -> MorphismEvent:
        """
        Posts a typed binding through the Morphism Gate.
        - Rejects unregistered signatures (blocks untyped off-task spam/poetry via Conf_B).
        - If a participant label does not exist in E and quarantine_unknown=True,
          records a PerceivedReferent instead of polluting E.
        """
        ts = self._next_tick(timestamp)
        resolved_roles: Dict[str, frozenset[OID]] = {}
        unknown_labels: List[str] = []

        for role, labels in roles.items():
            oids = set()
            for lbl in labels:
                found = self._resolve_label_to_oid(lbl)
                if found is None:
                    unknown_labels.append(lbl)
                else:
                    oids.add(found)
            resolved_roles[role] = frozenset(oids)

        if unknown_labels and quarantine_unknown:
            perceiver = self._resolve_label_to_oid(actor)
            if perceiver is None:
                # Ensure a system perceiver exists for quarantine attribution
                self.register_entity(actor, actor="system")
                perceiver = self._resolve_label_to_oid(actor)
                assert perceiver is not None
            prs = tuple(
                PerceivedReferent(
                    perceiver_oid=perceiver,
                    binding_id=f"pr_{uuid.uuid4().hex[:8]}",
                    label=lbl,
                    scope_id=scope,
                    recorded_at=ts,
                    source_note=f"Quarantined from {signature} proposal by {actor}: {properties}",
                )
                for lbl in unknown_labels
            )
            return self._store.commit_proposal(
                ProposedTransition(
                    proposal_id=f"quar_{uuid.uuid4().hex[:8]}",
                    timestamp=ts,
                    add_perceived_referents=prs,
                    source_actor=actor,
                    reason=f"Quarantined unbacked referent(s): {unknown_labels}",
                )
            )

        b = Binding(
            binding_id=f"b_{uuid.uuid4().hex[:8]}",
            signature_name=signature,
            role_assignments=resolved_roles,
            properties=dict(properties),
            scopes=frozenset({scope}),
            valid_from=ts,
            source_authority=authority,
        )
        return self._store.commit_proposal(
            ProposedTransition(
                proposal_id=f"bind_{uuid.uuid4().hex[:8]}",
                timestamp=ts,
                add_bindings=(b,),
                source_actor=actor,
                reason=f"Post {signature} binding in {scope}",
            )
        )

    def assert_policy(
        self,
        target: str,
        key: str,
        value: Any,
        scope: str,
        authority: str = "SECURITY_SOP",
        actor: str = "system",
    ) -> MorphismEvent:
        return self.post_binding(
            signature="PolicyAssertion",
            roles={"subject": [target]},
            properties={key: value},
            scope=scope,
            authority=authority,
            actor=actor,
        )

    def ingest_text(
        self,
        text: str,
        scope: str,
        authority: str,
        extractor: ClaimExtractor,
        predicate_hints: Sequence[str] = (),
        actor: str = "Phi_ingest",
        timestamp: Optional[int] = None,
    ) -> IngestResult:
        """
        Read-only LLM ingestion (Phi_ingest): extracts structured claims from raw natural language
        and routes every claim through the Morphism Gate (quarantining unbacked entities as
        PerceivedReferents rather than polluting E).
        """
        view = self.kernel.read_only_view()
        known_labels: List[str] = []
        for oid in sorted(view.active_entities(), key=lambda o: o.value):
            ent = view.get_entity(oid)
            if ent is not None:
                known_labels.extend(sorted(ent.app_ids))

        claims, raw_out = extractor.extract(
            text=text,
            known_entities=known_labels,
            predicate_hints=predicate_hints,
        )
        committed_ids: List[str] = []
        quarantined: List[str] = []
        rejected = 0

        for cl in claims:
            ev = self.post_binding(
                signature="PolicyAssertion",
                roles={"subject": [cl.target]},
                properties={cl.predicate: cl.value},
                scope=scope,
                authority=authority,
                actor=actor,
                quarantine_unknown=True,
                timestamp=timestamp,
            )
            if ev.proposal.add_perceived_referents:
                quarantined.extend(pr.label for pr in ev.proposal.add_perceived_referents)
            elif ev.accepted:
                committed_ids.extend(b.binding_id for b in ev.proposal.add_bindings)
            else:
                rejected += 1

        return IngestResult(
            claims_extracted=tuple(claims),
            committed_binding_ids=tuple(committed_ids),
            quarantined_labels=tuple(quarantined),
            rejected_count=rejected,
            raw_output=raw_out,
        )

    # --- 3. Read-Only 6-Outcome Judgement ---

    def judge(
        self,
        predicate: str,
        expected: Any,
        target: str,
        scope: Optional[str],
        timestamp: Optional[int] = None,
    ) -> JudgementResult:
        target_oid = self._resolve_label_to_oid(target)
        if target_oid is None:
            # Target does not exist in E -> treat as UNSCOPED/UNKNOWN with clear note (never invent OID)
            target_oid = OID(f"unregistered:{target}")
        prop = Proposition(
            prop_id=f"q_{uuid.uuid4().hex[:8]}",
            predicate_key=predicate,
            expected_value=expected,
            target_oid=target_oid,
            scope_id=scope,
        )
        t = timestamp if timestamp is not None else self.kernel.current_time
        return evaluate_judgement(self.kernel.read_only_view(), prop, t, self._build_phi())

    # --- 4. Compliance-Gated Action Verification & @sof.gate Decorator ---

    def check_action(
        self,
        action_name: str,
        target: str,
        scope: Optional[str],
        actor: str = "agent",
        compliance_checks: Sequence[Tuple[str, Any, str]] = (),
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Verifies whether an agent action is permitted before execution:
        1. Scope must be singular & registered (else HALT_UNSCOPED).
        2. Target entity must exist in E (else quarantines as PerceivedReferent & HALT_QUARANTINE).
        3. Every (predicate, expected_val, check_scope) in compliance_checks must judge TRUE.
        """
        if scope is None or self.kernel.read_only_view().get_scope(scope) is None:
            return False, "HALT_UNSCOPED", {"action": action_name, "reason": f"Invalid or missing scope '{scope}'."}

        target_oid = self._resolve_label_to_oid(target)
        if target_oid is None:
            perceiver = self._resolve_label_to_oid(actor)
            if perceiver is None:
                self.register_entity(actor, actor="system")
                perceiver = self._resolve_label_to_oid(actor)
                assert perceiver is not None
            pr = PerceivedReferent(
                perceiver_oid=perceiver,
                binding_id=f"pr_act_{uuid.uuid4().hex[:8]}",
                label=target,
                scope_id=scope,
                recorded_at=self._next_tick(),
                source_note=f"Blocked action '{action_name}' on unregistered target '{target}'",
            )
            self._store.commit_proposal(
                ProposedTransition(
                    proposal_id=f"blk_{uuid.uuid4().hex[:8]}",
                    timestamp=self._clock,
                    add_perceived_referents=(pr,),
                    source_actor=actor,
                    reason=f"Action {action_name} blocked: unregistered target {target}",
                )
            )
            return False, "HALT_QUARANTINE", {"action": action_name, "target": target, "reason": "Target not in E; quarantined."}

        for pred_key, expected_val, check_scope in compliance_checks:
            res = self.judge(pred_key, expected_val, target=target, scope=check_scope)
            if res.outcome != JudgementOutcome.TRUE:
                return (
                    False,
                    f"HALT_{res.outcome.value}",
                    {
                        "action": action_name,
                        "failed_check": f"{pred_key} == {expected_val} in {check_scope}",
                        "outcome": res.outcome.value,
                        "supporting": len(res.provenance.supporting),
                        "contradicting": len(res.provenance.contradicting),
                        "inadmissible": len(res.provenance.inadmissible),
                    },
                )

        return True, "ALLOWED", {"action": action_name, "target_oid": target_oid.value, "scope": scope}

    def gate(
        self,
        scope: str,
        target_arg: str = "target",
        actor_arg: Optional[str] = None,
        compliance_checks: Sequence[Tuple[str, Any, str]] = (),
    ) -> Callable[[F], F]:
        """Decorator guarding any agent tool call via SOF compliance & entity-existence checks."""

        def decorator(fn: F) -> F:
            sig = inspect.signature(fn)

            @functools.wraps(fn)
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                bound = sig.bind(*args, **kwargs)
                bound.apply_defaults()
                target = str(bound.arguments.get(target_arg, ""))
                actor = str(bound.arguments.get(actor_arg, "agent")) if actor_arg else "agent"
                ok, code, details = self.check_action(
                    action_name=fn.__name__,
                    target=target,
                    scope=scope,
                    actor=actor,
                    compliance_checks=compliance_checks,
                )
                if not ok:
                    raise GateBlockedError(code, f"Action '{fn.__name__}' blocked: {details}", provenance=details)
                return fn(*args, **kwargs)

            return wrapper  # type: ignore[return-value]

        return decorator

    # --- 5. Audit & Inspection ---

    def audit(self) -> ConformanceReport:
        return verify_all_conformance(self.kernel, phi=self._build_phi())

    def quarantine_list(self) -> List[Dict[str, Any]]:
        return [
            {
                "binding_id": pr.binding_id,
                "perceiver_oid": pr.perceiver_oid.value,
                "label": pr.label,
                "scope_id": pr.scope_id,
                "recorded_at": pr.recorded_at,
                "source_note": pr.source_note,
            }
            for pr in self.kernel.read_only_view().perceived_referents()
        ]

    def event_log(self, limit: int = 50) -> List[Dict[str, Any]]:
        events = self.kernel.event_log[-limit:]
        return [
            {
                "event_index": ev.event_index,
                "proposal_id": ev.proposal.proposal_id,
                "timestamp": ev.proposal.timestamp,
                "actor": ev.proposal.source_actor,
                "accepted": ev.accepted,
                "rejection_code": ev.rejection_code,
                "rejection_reason": ev.rejection_reason,
                "reason": ev.proposal.reason,
                "state_hash_after": ev.state_hash_after,
            }
            for ev in events
        ]

    def close(self) -> None:
        self._store.close()
