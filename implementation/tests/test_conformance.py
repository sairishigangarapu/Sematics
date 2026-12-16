"""Chapter 8 Conformance & Structural Rejection Test Suite (pytest)."""

from __future__ import annotations

import pytest

from sof_kernel import (
    OID,
    Binding,
    ConformanceViolation,
    Entity,
    EntityClass,
    JudgementOutcome,
    PhiFactory,
    ProposedTransition,
    Proposition,
    evaluate_judgement,
    verify_all_conformance,
)
from sof_kernel.factory import ECService, LambdaFactory, SoftwareFactoryAgentGate, create_factory_kernel


def test_ch8_structural_rejections():
    """Tests Chapter 8 §8.3 decidable rejection tests against the Morphism Gate."""
    k = create_factory_kernel()
    e1 = Entity(oid=OID("oid:svc-1"), app_ids=frozenset({"github:acme/payments"}))
    ev = k.commit_proposal(ProposedTransition(proposal_id="p1", timestamp=1, add_entities=(e1,)))
    assert ev.accepted

    # 1. Duplicate OID reuse rejected (Conf_E / V-I5)
    ev_dup = k.commit_proposal(ProposedTransition(proposal_id="p2", timestamp=2, add_entities=(e1,)))
    assert not ev_dup.accepted and ev_dup.rejection_code == "Conf_E"

    # 2. Direct ungated mutation raises V-M2
    with pytest.raises(ConformanceViolation) as exc:
        k.direct_update_forbidden()
    assert exc.value.code == "V-M2"

    # 3. Empty participants rejected (Conf_B)
    b_empty = Binding(
        binding_id="b_empty",
        signature_name="PolicyAssertion",
        role_assignments={},
        properties={"auth_method": "mTLS"},
        scopes=frozenset({"S_Prod"}),
        valid_from=2,
    )
    ev_empty = k.commit_proposal(ProposedTransition(proposal_id="p3", timestamp=2, add_bindings=(b_empty,)))
    assert not ev_empty.accepted and ev_empty.rejection_code == "Conf_B"

    # 4. Ghost participant rejected (BaseValid)
    b_ghost = Binding(
        binding_id="b_ghost",
        signature_name="DependsOn",
        role_assignments={"consumer": frozenset({e1.oid}), "provider": frozenset({OID("oid:ghost")})},
        properties={"dep_type": "runtime"},
        scopes=frozenset({"S_Prod"}),
        valid_from=2,
    )
    ev_ghost = k.commit_proposal(ProposedTransition(proposal_id="p4", timestamp=2, add_bindings=(b_ghost,)))
    assert not ev_ghost.accepted and ev_ghost.rejection_code == "BaseValid"

    # 5. Missing required property key rejected (Conf_B)
    e2 = Entity(oid=OID("oid:lib-1"))
    k.commit_proposal(ProposedTransition(proposal_id="p5", timestamp=2, add_entities=(e2,)))
    b_missing_key = Binding(
        binding_id="b_missing",
        signature_name="DependsOn",
        role_assignments={"consumer": frozenset({e1.oid}), "provider": frozenset({e2.oid})},
        properties={},  # missing required 'dep_type'
        scopes=frozenset({"S_Prod"}),
        valid_from=2,
    )
    ev_mk = k.commit_proposal(ProposedTransition(proposal_id="p6", timestamp=2, add_bindings=(b_missing_key,)))
    assert not ev_mk.accepted and ev_mk.rejection_code == "Conf_B"

    # 6. Self-basis emergence rejected (Axiom 9)
    e_self = Entity(
        oid=OID("oid:self-em"),
        entity_class=EntityClass.EMERGENT,
        emergent_basis=frozenset({OID("oid:self-em")}),
    )
    ev_self = k.commit_proposal(ProposedTransition(proposal_id="p7", timestamp=2, add_entities=(e_self,)))
    assert not ev_self.accepted and ev_self.rejection_code == "Axiom_9"

    # 7. Unregistered scope rejected (Conf_S)
    b_bad_scope = Binding(
        binding_id="b_bad_scope",
        signature_name="PolicyAssertion",
        role_assignments={"subject": frozenset({e1.oid})},
        properties={"auth_method": "mTLS"},
        scopes=frozenset({"S_NonExistent"}),
        valid_from=2,
    )
    ev_bs = k.commit_proposal(ProposedTransition(proposal_id="p8", timestamp=2, add_bindings=(b_bad_scope,)))
    assert not ev_bs.accepted and ev_bs.rejection_code == "Conf_S"

    assert verify_all_conformance(k).passed


def test_all_six_judgement_outcomes_and_non_mutativity():
    """Verifies TRUE, FALSE, UNKNOWN, INSUFFICIENT, CONFLICTED, UNSCOPED + Theorem 5.6."""
    k = create_factory_kernel()
    phi = PhiFactory.build()
    svc = Entity(oid=OID("oid:payments"))
    k.commit_proposal(ProposedTransition(proposal_id="p1", timestamp=1, add_entities=(svc,)))

    # 1. UNKNOWN: no grounds exist
    p_unk = Proposition("q_unk", "auth_method", "mTLS", svc.oid, "S_Prod")
    assert evaluate_judgement(k.read_only_view(), p_unk, 1, phi).outcome == JudgementOutcome.UNKNOWN

    # 2. UNSCOPED: missing scope
    p_unsc = Proposition("q_unsc", "auth_method", "mTLS", svc.oid, None)
    assert evaluate_judgement(k.read_only_view(), p_unsc, 1, phi).outcome == JudgementOutcome.UNSCOPED

    # 3. INSUFFICIENT: only low-authority Slack ground in S_Prod
    b_slack = Binding(
        binding_id="b_slack",
        signature_name="PolicyAssertion",
        role_assignments={"subject": frozenset({svc.oid})},
        properties={"auth_method": "API-Key"},
        scopes=frozenset({"S_Prod"}),
        valid_from=1,
        source_authority="SLACK_THREAD",
    )
    k.commit_proposal(ProposedTransition(proposal_id="p2", timestamp=2, add_bindings=(b_slack,)))
    res_insuff = evaluate_judgement(k.read_only_view(), p_unk, 2, phi)
    assert res_insuff.outcome == JudgementOutcome.INSUFFICIENT
    assert len(res_insuff.provenance.inadmissible) == 1

    # 4. TRUE: authoritative Security SOP supports mTLS in S_Prod
    b_sop = Binding(
        binding_id="b_sop",
        signature_name="PolicyAssertion",
        role_assignments={"subject": frozenset({svc.oid})},
        properties={"auth_method": "mTLS"},
        scopes=frozenset({"S_Prod", "S_Draft"}),
        valid_from=3,
        source_authority="SECURITY_SOP",
    )
    k.commit_proposal(ProposedTransition(proposal_id="p3", timestamp=3, add_bindings=(b_sop,)))
    res_true = evaluate_judgement(k.read_only_view(), p_unk, 3, phi)
    assert res_true.outcome == JudgementOutcome.TRUE

    # 5. FALSE: querying opposite value
    p_false = Proposition("q_false", "auth_method", "OAuth2", svc.oid, "S_Prod")
    assert evaluate_judgement(k.read_only_view(), p_false, 3, phi).outcome == JudgementOutcome.FALSE

    # 6. CONFLICTED: second authoritative doc contradicts mTLS in fail-closed S_Prod
    b_rfc = Binding(
        binding_id="b_rfc",
        signature_name="PolicyAssertion",
        role_assignments={"subject": frozenset({svc.oid})},
        properties={"auth_method": "OAuth2"},
        scopes=frozenset({"S_Prod", "S_Draft"}),
        valid_from=4,
        source_authority="RATIFIED_RFC",
    )
    k.commit_proposal(ProposedTransition(proposal_id="p4", timestamp=4, add_bindings=(b_rfc,)))
    res_conf = evaluate_judgement(k.read_only_view(), p_unk, 4, phi)
    assert res_conf.outcome == JudgementOutcome.CONFLICTED
    assert len(res_conf.provenance.supporting) == 1
    assert len(res_conf.provenance.contradicting) == 1

    # In S_Draft, recency breaks the tie (b_rfc at t=4 > b_sop at t=3) while preserving both in Prov
    p_draft = Proposition("q_draft", "auth_method", "mTLS", svc.oid, "S_Draft")
    res_draft = evaluate_judgement(k.read_only_view(), p_draft, 4, phi)
    assert res_draft.outcome == JudgementOutcome.FALSE
    assert res_draft.resolved_under_conflict is True
    assert len(res_draft.provenance.supporting) == 1
    assert len(res_draft.provenance.contradicting) == 1

    report = verify_all_conformance(k, phi=phi, sample_propositions=[p_unk, p_unsc, p_false, p_draft])
    assert report.passed


def test_perceived_referent_quarantine_and_lambda_cascade():
    """Verifies hallucinated referents never enter E, and LambdaFactory routes through Morphism Gate."""
    k = create_factory_kernel()
    agent = Entity(oid=OID("oid:agent-1"))
    rfc = Entity(oid=OID("oid:rfc-99"))
    api_v1 = Entity(oid=OID("oid:api-v1"))
    svc = Entity(oid=OID("oid:billing"))
    k.commit_proposal(ProposedTransition(proposal_id="p1", timestamp=1, add_entities=(agent, rfc, api_v1, svc)))

    dep = Binding(
        binding_id="b_dep_1",
        signature_name="DependsOn",
        role_assignments={"consumer": frozenset({svc.oid}), "provider": frozenset({api_v1.oid})},
        properties={"dep_type": "http"},
        scopes=frozenset({"S_Prod"}),
        valid_from=1,
    )
    k.commit_proposal(ProposedTransition(proposal_id="p2", timestamp=1, add_bindings=(dep,)))

    gate = SoftwareFactoryAgentGate(k)
    ev = gate.ingest_llm_claim(
        claim_id="halluc-1",
        perceiver_oid=agent.oid,
        claimed_target_label="corp-auth-v3",
        known_target_oid=None,
        scope_id="S_Draft",
        timestamp=2,
        predicate_key="auth_method",
        predicate_value="mTLS",
    )
    assert ev.accepted
    assert len(k.read_only_view().active_entities()) == 4  # Hallucinated label NOT added to E
    assert len(k.read_only_view().perceived_referents()) == 1

    # LambdaFactory deprecation cascade
    lam = LambdaFactory()
    events = lam.propagate_deprecation(k, rfc.oid, api_v1.oid, timestamp=3)
    assert len(events) == 2 and all(e.accepted for e in events)
    mig_bindings = [b for b in k.read_only_view().active_bindings() if b.signature_name == "RequiresMigration"]
    assert len(mig_bindings) == 1
    assert verify_all_conformance(k).passed


def test_oid_invariance_and_emergent_persistence():
    """Verifies OID stays invariant across App-ID renames and emergent owner handoff."""
    k = create_factory_kernel()
    repo = Entity(oid=OID("oid:repo-1"), app_ids=frozenset({"github:acme/pay-old"}))
    deploy = Entity(oid=OID("oid:deploy-1"))
    owner_a = Entity(oid=OID("oid:team-alpha"))
    owner_b = Entity(oid=OID("oid:team-beta"))
    k.commit_proposal(ProposedTransition("p1", 1, add_entities=(repo, deploy, owner_a, owner_b)))

    b_struct = Binding(
        binding_id="b_svc_1",
        signature_name="ServiceStructure",
        role_assignments={"repo": frozenset({repo.oid}), "deploy": frozenset({deploy.oid}), "owner": frozenset({owner_a.oid})},
        properties={"service_name": "payments"},
        scopes=frozenset({"S_Prod"}),
        valid_from=1,
    )
    k.commit_proposal(ProposedTransition("p2", 1, add_bindings=(b_struct,)))
    assert ECService.check_service_emergence(k, repo.oid, deploy.oid, owner_a.oid, "S_Prod", 1)

    svc_em = Entity(
        oid=OID("oid:em-payments"),
        entity_class=EntityClass.EMERGENT,
        emergent_basis=frozenset({repo.oid, deploy.oid, owner_a.oid}),
    )
    k.commit_proposal(ProposedTransition("p3", 2, add_entities=(svc_em,)))

    # Rename GitHub repo (app_id changes, OID remains identical)
    k.commit_proposal(ProposedTransition("p4", 3, update_app_ids=((repo.oid, frozenset({"github:acme/pay-v2"})),)))
    updated_repo = k.read_only_view().get_entity(repo.oid)
    assert updated_repo is not None and updated_repo.oid == OID("oid:repo-1")
    assert "github:acme/pay-v2" in updated_repo.app_ids

    # Replay parity check (V-H3)
    assert k.replay_and_verify_parity()
    assert verify_all_conformance(k).passed
