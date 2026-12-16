"""Read-Only Typed Interpretation Phi & 6-Outcome Judgement Engine (Ch 5, Ch 9 §9.8)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from .kernel import ReadOnlyStateView
from .types import (
    Binding,
    GroundAtom,
    JudgementOutcome,
    JudgementResult,
    Proposition,
    ProvenanceNode,
)

# Authority partial order for S_Draft conflict resolution (Paper/03_Factory_Parameter_Instantiation.md)
DEFAULT_AUTHORITY_RANK: Dict[str, int] = {
    "COMPLIANCE_POLICY": 100,
    "RATIFIED_RFC": 80,
    "SECURITY_SOP": 80,
    "MERGED_PR": 60,
    "JIRA_TICKET": 40,
    "SLACK_THREAD": 20,
    "LLM_EXTRACTION": 10,
    "SYSTEM": 50,
}


@dataclass(frozen=True)
class PhiParameters:
    """
    Seven typed Phi-parameter slots (Ch 5 §5.1, Final_Output/13_Core_vs_Extension_Table.md).
    Strictly read-only over ReadOnlyStateView (Theorem 5.2, Theorem 5.6).
    """

    name: str
    rel_fn: Callable[[Binding, Proposition, str, int], bool]
    adm_fn: Callable[[Binding, Proposition, str, int], Tuple[bool, Optional[str]]]
    pol_fn: Callable[[Binding, Proposition], str]  # "SUPPORT" | "CONTRADICT" | "NEUTRAL"
    res_fn: Callable[[Tuple[GroundAtom, ...], Tuple[GroundAtom, ...], str], Optional[Tuple[JudgementOutcome, str]]]
    token_budget: int = 64


class PhiFactory:
    """
    Concrete Phi_Factory instantiation from Paper/03_Factory_Parameter_Instantiation.md.
    - S_Prod & S_Compliance: Fail-closed (res_Phi = bot -> CONFLICTED).
    - S_Draft: Authority-precedence resolution, preserving all conflicting grounds in Prov.
    """

    @staticmethod
    def build(
        name: str = "Phi_Factory_v1",
        fail_closed_scopes: Tuple[str, ...] = ("S_Prod", "S_Compliance"),
        min_authority_by_scope: Optional[Dict[str, int]] = None,
        token_budget: int = 64,
    ) -> PhiParameters:
        min_auth = min_authority_by_scope or {
            "S_Prod": 60,        # Requires at least MERGED_PR / SECURITY_SOP / RATIFIED_RFC
            "S_Compliance": 80,  # Requires SECURITY_SOP / COMPLIANCE_POLICY / RATIFIED_RFC
            "S_Staging": 40,     # Allows JIRA_TICKET and above
            "S_Draft": 0,        # Allows Slack / LLM drafts
        }

        def rel_fn(b: Binding, prop: Proposition, scope_id: str, t: int) -> bool:
            if prop.target_oid not in b.participants():
                return False
            if prop.predicate_key not in b.properties:
                return False
            # Relevant if active in scope at t, OR exists in scope's temporal window
            return b.is_valid_at(scope_id, t)

        def adm_fn(b: Binding, _prop: Proposition, scope_id: str, _t: int) -> Tuple[bool, Optional[str]]:
            rank = DEFAULT_AUTHORITY_RANK.get(b.source_authority, 0)
            required = min_auth.get(scope_id, 0)
            if rank < required:
                return (
                    False,
                    f"Source '{b.source_authority}' (rank {rank}) below required threshold {required} for {scope_id}.",
                )
            return (True, None)

        def pol_fn(b: Binding, prop: Proposition) -> str:
            val = b.properties.get(prop.predicate_key)
            if val is None:
                return "NEUTRAL"
            if val == prop.expected_value:
                return "SUPPORT"
            if isinstance(val, str) and isinstance(prop.expected_value, str):
                v_norm = val.strip().lower()
                e_norm = prop.expected_value.strip().lower()
                if v_norm == e_norm or v_norm.startswith(e_norm + " "):
                    return "SUPPORT"
            return "CONTRADICT"

        def res_fn(
            supporting: Tuple[GroundAtom, ...],
            contradicting: Tuple[GroundAtom, ...],
            scope_id: str,
        ) -> Optional[Tuple[JudgementOutcome, str]]:
            # Fail-closed in critical scopes: res_Phi = bot -> CONFLICTED
            if scope_id in fail_closed_scopes:
                return None

            # Authority-precedence + recency in non-critical scopes (e.g., S_Draft)
            def best_score(atoms: Tuple[GroundAtom, ...]) -> Tuple[int, int]:
                return max(
                    (DEFAULT_AUTHORITY_RANK.get(a.source_authority, 0), a.timestamp)
                    for a in atoms
                )

            sup_score = best_score(supporting)
            cnt_score = best_score(contradicting)
            if sup_score > cnt_score:
                return (JudgementOutcome.TRUE, f"Authority-precedence ({sup_score} > {cnt_score})")
            if cnt_score > sup_score:
                return (JudgementOutcome.FALSE, f"Authority-precedence ({cnt_score} > {sup_score})")
            return None  # Incomparable / tied -> CONFLICTED

        return PhiParameters(
            name=name,
            rel_fn=rel_fn,
            adm_fn=adm_fn,
            pol_fn=pol_fn,
            res_fn=res_fn,
            token_budget=token_budget,
        )


def evaluate_judgement(
    view: ReadOnlyStateView,
    prop: Proposition,
    t: int,
    phi: PhiParameters,
) -> JudgementResult:
    """
    Evaluates J(P, e, S, t, Phi) -> J with complete Provenance (Defs 5.10–5.12, Theorem 5.4, Prop 5.7).
    Mutually exclusive & exhaustive over {TRUE, FALSE, UNKNOWN, INSUFFICIENT, CONFLICTED, UNSCOPED}.
    """
    # 1. Scope singularity check (Def 5.11 -> UNSCOPED)
    if prop.scope_id is None or view.get_scope(prop.scope_id) is None:
        prov = ProvenanceNode(
            proposition_id=prop.prop_id,
            target_oid=prop.target_oid,
            scope_id=prop.scope_id,
            timestamp=t,
            phi_name=phi.name,
            outcome=JudgementOutcome.UNSCOPED,
            supporting=(),
            contradicting=(),
            inadmissible=(),
            notes=("Proposition lacks a valid singular Scope (Def 5.11).",),
        )
        return JudgementResult(outcome=JudgementOutcome.UNSCOPED, provenance=prov)

    scope_id = prop.scope_id

    # 2. Gather context kappa(e, S, t) via Sel_Phi & Rel_Phi (strictly read-only)
    selected_bindings: List[Binding] = []
    for b in view.active_bindings():
        if phi.rel_fn(b, prop, scope_id, t):
            selected_bindings.append(b)
            if len(selected_bindings) >= phi.token_budget:
                break

    # 3. Partition into admissible (SUPPORT / CONTRADICT) vs inadmissible grounds
    supporting: List[GroundAtom] = []
    contradicting: List[GroundAtom] = []
    inadmissible: List[GroundAtom] = []

    for b in selected_bindings:
        is_adm, reason = phi.adm_fn(b, prop, scope_id, t)
        pol = phi.pol_fn(b, prop)
        atom = GroundAtom(
            binding_id=b.binding_id,
            scope_id=scope_id,
            key=prop.predicate_key,
            value=b.properties.get(prop.predicate_key),
            source_authority=b.source_authority,
            timestamp=b.valid_from,
            admissible=is_adm,
            inadmissible_reason=reason,
            polarity=pol,
        )
        if not is_adm:
            inadmissible.append(atom)
        elif pol == "SUPPORT":
            supporting.append(atom)
        elif pol == "CONTRADICT":
            contradicting.append(atom)

    sup_t = tuple(supporting)
    cnt_t = tuple(contradicting)
    inadm_t = tuple(inadmissible)

    # 4. Mutually exclusive outcome semantics (Def 5.12)
    resolved_under_conflict = False
    policy_note: Optional[str] = None

    if not sup_t and not cnt_t:
        if not inadm_t:
            outcome = JudgementOutcome.UNKNOWN
        else:
            outcome = JudgementOutcome.INSUFFICIENT
    elif sup_t and not cnt_t:
        outcome = JudgementOutcome.TRUE
    elif cnt_t and not sup_t:
        outcome = JudgementOutcome.FALSE
    else:
        # Both sup != empty and cnt != empty
        resolution = phi.res_fn(sup_t, cnt_t, scope_id)
        if resolution is None:
            outcome = JudgementOutcome.CONFLICTED
        else:
            outcome, policy_note = resolution
            resolved_under_conflict = True

    prov = ProvenanceNode(
        proposition_id=prop.prop_id,
        target_oid=prop.target_oid,
        scope_id=scope_id,
        timestamp=t,
        phi_name=phi.name,
        outcome=outcome,
        supporting=sup_t,
        contradicting=cnt_t,
        inadmissible=inadm_t,
        conflict_policy_applied=policy_note,
    )
    return JudgementResult(
        outcome=outcome,
        provenance=prov,
        resolved_under_conflict=resolved_under_conflict,
    )
