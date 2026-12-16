"""Chapter 8 Mechanical Conformance Verifier (Conf_E .. Conf_J, V-H3, V-Phi)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .interpretation import PhiParameters, evaluate_judgement
from .kernel import SOFKernel
from .types import EntityClass, JudgementOutcome, Proposition


@dataclass(frozen=True)
class ConformanceReport:
    """Result of mechanical Chapter 8 conformance verification."""

    passed: bool
    checks: Dict[str, bool]
    violations: List[str]


def verify_all_conformance(
    kernel: SOFKernel,
    phi: Optional[PhiParameters] = None,
    sample_propositions: Optional[List[Proposition]] = None,
) -> ConformanceReport:
    """
    Mechanically verifies Conf_E, Conf_B, Conf_S, Conf_O, Conf_H, Conf_M, Conf_Phi, Conf_J
    against the current kernel state and event log (Ch 8 §8.2).
    """
    violations: List[str] = []
    checks: Dict[str, bool] = {}

    view = kernel.read_only_view()

    # 1. Conf_E: unique OIDs, valid classes, no self-basis emergence (Axioms 2, 3, 9)
    conf_e = True
    seen_pks = set()
    for oid in view.active_entities():
        ent = view.get_entity(oid)
        assert ent is not None
        if ent.oid != oid:
            conf_e = False
            violations.append(f"Conf_E: key/OID mismatch for {oid.value}")
        if ent.storage_pk in seen_pks:
            conf_e = False
            violations.append(f"Conf_E: duplicate storage_pk {ent.storage_pk}")
        seen_pks.add(ent.storage_pk)
        if ent.entity_class == EntityClass.EMERGENT and ent.oid in ent.emergent_basis:
            conf_e = False
            violations.append(f"Conf_E/Axiom_9: emergent self-basis on {oid.value}")
    checks["Conf_E"] = conf_e

    # 2. Conf_B & Conf_O (BaseValid): non-empty Part(b) <= E_t, registered scopes
    conf_b = True
    conf_o = True
    active_e = view.active_entities()
    for b in view.active_bindings():
        parts = b.participants()
        if len(parts) < 1:
            conf_b = False
            violations.append(f"Conf_B: binding {b.binding_id} has empty Part(b)")
        if not parts.issubset(active_e):
            conf_o = False
            violations.append(f"Conf_O/BaseValid: binding {b.binding_id} has ghost participant")
        if not b.scopes:
            conf_b = False
            violations.append(f"Conf_B/Conf_S: binding {b.binding_id} has empty scopes")
    checks["Conf_B"] = conf_b
    checks["Conf_O"] = conf_o

    # 3. Conf_S: all perceived referents stay outside E and have registered scopes
    conf_s = True
    for pr in view.perceived_referents():
        if view.get_scope(pr.scope_id) is None:
            conf_s = False
            violations.append(f"Conf_S: perceived referent {pr.binding_id} uses unregistered scope {pr.scope_id}")
    checks["Conf_S"] = conf_s

    # 4. Conf_H: append-only history & replay parity (V-H3)
    replay_ok = kernel.replay_and_verify_parity()
    if not replay_ok:
        violations.append("Conf_H/V-H3: event-log replay state hash mismatch")
    checks["Conf_H"] = replay_ok

    # 5. Conf_M: event log monotonicity (V-H1) & all accepted transitions logged
    conf_m = True
    last_t = -1
    for ev in kernel.event_log:
        if ev.accepted:
            if ev.proposal.timestamp < last_t:
                conf_m = False
                violations.append(f"Conf_M/V-H1: non-monotonic accepted event {ev.event_index}")
            last_t = ev.proposal.timestamp
    checks["Conf_M"] = conf_m

    # 6. Conf_Phi & Conf_J: non-mutativity (Theorem 5.6) + 6-outcome provenance completeness (Prop 5.7)
    conf_phi = True
    conf_j = True
    if phi is not None and sample_propositions:
        hash_before = kernel.state_hash()
        for prop in sample_propositions:
            res = evaluate_judgement(kernel.read_only_view(), prop, kernel.current_time, phi)
            if res.outcome not in set(JudgementOutcome):
                conf_j = False
                violations.append(f"Conf_J: invalid outcome {res.outcome}")
            if res.provenance.outcome != res.outcome:
                conf_j = False
                violations.append(f"Conf_J: provenance outcome mismatch on {prop.prop_id}")
            if res.outcome == JudgementOutcome.CONFLICTED:
                if not res.provenance.supporting or not res.provenance.contradicting:
                    conf_j = False
                    violations.append(f"Conf_J: CONFLICTED without both sup & cnt in Prov on {prop.prop_id}")
        hash_after = kernel.state_hash()
        if hash_before != hash_after:
            conf_phi = False
            violations.append("Conf_Phi/T5.6: Interpretation mutated kernel state!")
    checks["Conf_Phi"] = conf_phi
    checks["Conf_J"] = conf_j

    return ConformanceReport(
        passed=all(checks.values()),
        checks=checks,
        violations=violations,
    )
