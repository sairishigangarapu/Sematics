"""Knowledge & Software Factory Layer over the SOF Kernel (Paper/03_Factory_Parameter_Instantiation.md)."""

from __future__ import annotations

from typing import FrozenSet, List, Optional, Tuple

from .interpretation import PhiFactory, PhiParameters, evaluate_judgement
from .kernel import SOFKernel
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


def create_factory_kernel() -> SOFKernel:
    """Initializes an SOFKernel with standard Enterprise Knowledge & Software Factory scopes and signatures."""
    kernel = SOFKernel()

    # Register canonical Factory scopes (Paper/03 §2.1)
    for sid, kind, mode in [
        ("S_Prod", ScopeKind.OPERATIONAL, ScopeMode.STRICT),
        ("S_Staging", ScopeKind.OPERATIONAL, ScopeMode.STRICT),
        ("S_Draft", ScopeKind.EPISTEMIC, ScopeMode.OPEN_REFERENCE),
        ("S_Compliance", ScopeKind.INSTITUTIONAL, ScopeMode.STRICT),
    ]:
        kernel.register_scope(Scope(scope_id=sid, kind=kind, mode=mode))

    # Register canonical Factory binding signatures
    kernel.register_signature(
        BindingSignature(
            name="PolicyAssertion",
            roles=frozenset({"subject", "source"}),
            cardinalities={"subject": (1, 1), "source": (0, 1)},
            required_keys=frozenset(),
            allowed_keys=frozenset({"auth_method", "allow_rate_limit_bypass", "pii_encryption", "status"}),
        )
    )
    kernel.register_signature(
        BindingSignature(
            name="DependsOn",
            roles=frozenset({"consumer", "provider"}),
            cardinalities={"consumer": (1, 1), "provider": (1, 1)},
            required_keys=frozenset({"dep_type"}),
            allowed_keys=frozenset({"dep_type", "version"}),
        )
    )
    kernel.register_signature(
        BindingSignature(
            name="Deprecates",
            roles=frozenset({"rfc", "target"}),
            cardinalities={"rfc": (1, 1), "target": (1, 1)},
            required_keys=frozenset({"status"}),
            allowed_keys=frozenset({"status", "sunset_at"}),
        )
    )
    kernel.register_signature(
        BindingSignature(
            name="RequiresMigration",
            roles=frozenset({"service", "deprecated_target"}),
            cardinalities={"service": (1, 1), "deprecated_target": (1, 1)},
            required_keys=frozenset({"derived_by"}),
            allowed_keys=frozenset({"derived_by", "priority"}),
        )
    )
    kernel.register_signature(
        BindingSignature(
            name="ServiceStructure",
            roles=frozenset({"repo", "deploy", "owner"}),
            cardinalities={"repo": (1, 1), "deploy": (1, 1), "owner": (1, 1)},
            required_keys=frozenset({"service_name"}),
            allowed_keys=frozenset({"service_name"}),
        )
    )
    return kernel


class LambdaFactory:
    """
    Cycle-guarded Consequence Rule Engine (Paper/03 §2.3, Open Problem #7).
    All derived consequences are emitted as ProposedTransitions and MUST pass the Morphism Gate.
    """

    def __init__(self, max_depth: int = 8) -> None:
        self.max_depth = max_depth

    def propagate_deprecation(
        self,
        kernel: SOFKernel,
        rfc_oid: OID,
        deprecated_oid: OID,
        timestamp: int,
        scope_id: str = "S_Prod",
    ) -> List[MorphismEvent]:
        """
        Rule lambda_1: committing Deprecates(rfc, target) proposes RequiresMigration(s, target)
        for every entity s bound to target via DependsOn(s, target).
        """
        events: List[MorphismEvent] = []
        dep_binding = Binding(
            binding_id=f"b_deprecates_{deprecated_oid.value}_{timestamp}",
            signature_name="Deprecates",
            role_assignments={"rfc": frozenset({rfc_oid}), "target": frozenset({deprecated_oid})},
            properties={"status": "DEPRECATED"},
            scopes=frozenset({scope_id}),
            valid_from=timestamp,
            source_authority="RATIFIED_RFC",
        )
        ev0 = kernel.commit_proposal(
            ProposedTransition(
                proposal_id=f"p_dep_{timestamp}",
                timestamp=timestamp,
                add_bindings=(dep_binding,),
                source_actor="LambdaFactory",
                reason="Commit deprecation binding",
            )
        )
        events.append(ev0)
        if not ev0.accepted:
            return events

        # Discover dependent consumers via read-only view
        view = kernel.read_only_view()
        migration_bindings: List[Binding] = []
        seen_pairs: set[Tuple[OID, OID]] = set()
        for b in view.active_bindings():
            if b.signature_name == "DependsOn" and b.is_valid_at(scope_id, timestamp):
                if deprecated_oid in b.role_assignments.get("provider", frozenset()):
                    for consumer in b.role_assignments.get("consumer", frozenset()):
                        pair = (consumer, deprecated_oid)
                        if pair in seen_pairs or len(migration_bindings) >= self.max_depth:
                            continue
                        seen_pairs.add(pair)
                        migration_bindings.append(
                            Binding(
                                binding_id=f"b_mig_{consumer.value}_{deprecated_oid.value}_{timestamp}",
                                signature_name="RequiresMigration",
                                role_assignments={
                                    "service": frozenset({consumer}),
                                    "deprecated_target": frozenset({deprecated_oid}),
                                },
                                properties={"derived_by": "lambda_1"},
                                scopes=frozenset({scope_id}),
                                valid_from=timestamp,
                                source_authority="SYSTEM",
                            )
                        )

        if migration_bindings:
            ev1 = kernel.commit_proposal(
                ProposedTransition(
                    proposal_id=f"p_mig_{timestamp}",
                    timestamp=timestamp,
                    add_bindings=tuple(migration_bindings),
                    source_actor="LambdaFactory",
                    reason="lambda_1 API deprecation cascade",
                )
            )
            events.append(ev1)
        return events


class ECService:
    """
    Domain-scoped Emergence Criterion (Paper/03 §2.4).
    Explicitly labeled as an implementation/application predicate, never Core v1.
    """

    @staticmethod
    def check_service_emergence(
        kernel: SOFKernel,
        repo_oid: OID,
        deploy_oid: OID,
        owner_oid: OID,
        scope_id: str,
        t: int,
    ) -> bool:
        view = kernel.read_only_view()
        if not all(view.exists_in_scope(o, scope_id, t) for o in (repo_oid, deploy_oid, owner_oid)):
            return False
        for b in view.active_bindings():
            if b.signature_name == "ServiceStructure" and b.is_valid_at(scope_id, t):
                if (
                    repo_oid in b.role_assignments.get("repo", frozenset())
                    and deploy_oid in b.role_assignments.get("deploy", frozenset())
                    and owner_oid in b.role_assignments.get("owner", frozenset())
                ):
                    return True
        return False


class SoftwareFactoryAgentGate:
    """
    Wraps a Software Factory coding agent query against the SOF Kernel.
    Halts automated code generation/merge whenever J returns CONFLICTED, UNSCOPED, or INSUFFICIENT.
    """

    def __init__(self, kernel: SOFKernel, phi: Optional[PhiParameters] = None) -> None:
        self.kernel = kernel
        self.phi = phi or PhiFactory.build()

    def query_policy(self, prop: Proposition, t: int) -> Tuple[bool, JudgementResult]:
        """Returns (safe_to_proceed, JudgementResult). Only TRUE/FALSE allow automated execution."""
        view = self.kernel.read_only_view()
        res = evaluate_judgement(view, prop, t, self.phi)
        safe = res.outcome in (JudgementOutcome.TRUE, JudgementOutcome.FALSE)
        return (safe, res)

    def ingest_llm_claim(
        self,
        claim_id: str,
        perceiver_oid: OID,
        claimed_target_label: str,
        known_target_oid: Optional[OID],
        scope_id: str,
        timestamp: int,
        predicate_key: str,
        predicate_value: object,
    ) -> MorphismEvent:
        """
        Knowledge Factory ingestion boundary:
        - If claimed_target_label has no backing OID in E, quarantine as PerceivedReferent (Audit C-7).
        - Otherwise, commit as a low-authority LLM_EXTRACTION binding in scope_id via Morphism Gate.
        """
        view = self.kernel.read_only_view()
        if known_target_oid is None or not view.has_active_entity(known_target_oid):
            pr = PerceivedReferent(
                perceiver_oid=perceiver_oid,
                binding_id=f"pr_{claim_id}",
                label=claimed_target_label,
                scope_id=scope_id,
                recorded_at=timestamp,
                source_note=f"Unbacked LLM claim: {predicate_key}={predicate_value}",
            )
            return self.kernel.commit_proposal(
                ProposedTransition(
                    proposal_id=f"p_pr_{claim_id}",
                    timestamp=timestamp,
                    add_perceived_referents=(pr,),
                    source_actor="LLM_INGEST",
                    reason="Quarantine unbacked referent as PerceivedReferent",
                )
            )

        b = Binding(
            binding_id=f"b_llm_{claim_id}",
            signature_name="PolicyAssertion",
            role_assignments={"subject": frozenset({known_target_oid}), "source": frozenset({perceiver_oid})},
            properties={predicate_key: predicate_value},
            scopes=frozenset({scope_id}),
            valid_from=timestamp,
            source_authority="LLM_EXTRACTION",
        )
        return self.kernel.commit_proposal(
            ProposedTransition(
                proposal_id=f"p_llm_{claim_id}",
                timestamp=timestamp,
                add_bindings=(b,),
                source_actor="LLM_INGEST",
                reason="Gated LLM claim ingestion",
            )
        )
