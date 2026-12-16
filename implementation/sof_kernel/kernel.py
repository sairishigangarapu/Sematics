"""SOF Kernel: State, Scope, History, and Gated Morphism Engine (Ch 3, Ch 4, Ch 9)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from typing import Dict, FrozenSet, List, Optional, Tuple

from .types import (
    OID,
    Binding,
    BindingSignature,
    ConformanceViolation,
    Entity,
    EntityClass,
    MorphismEvent,
    PerceivedReferent,
    ProposedTransition,
    Scope,
)


class ReadOnlyStateView:
    """Strict read-only projection of O_t and BH for Interpretation Phi (Theorem 5.2, 5.6)."""

    def __init__(self, kernel: "SOFKernel") -> None:
        self._entities: Dict[OID, Entity] = dict(kernel._entities)
        self._retired_oids: FrozenSet[OID] = frozenset(kernel._retired_oids)
        self._bindings: Dict[str, Binding] = dict(kernel._bindings)
        self._binding_history: Tuple[Binding, ...] = tuple(kernel._binding_history)
        self._scopes: Dict[str, Scope] = dict(kernel._scopes)
        self._perceived: Tuple[PerceivedReferent, ...] = tuple(kernel._perceived_referents)
        self._current_time: int = kernel._current_time

    @property
    def current_time(self) -> int:
        return self._current_time

    def get_entity(self, oid: OID) -> Optional[Entity]:
        return self._entities.get(oid)

    def has_active_entity(self, oid: OID) -> bool:
        return oid in self._entities

    def get_scope(self, scope_id: str) -> Optional[Scope]:
        return self._scopes.get(scope_id)

    def active_entities(self) -> FrozenSet[OID]:
        return frozenset(self._entities.keys())

    def active_bindings(self) -> Tuple[Binding, ...]:
        return tuple(self._bindings.values())

    def binding_history(self, oid: Optional[OID] = None, scope_id: Optional[str] = None) -> Tuple[Binding, ...]:
        """Returns BH(e, S) — append-only history preserved across retirements (Prop 3.4)."""
        out = []
        for b in self._binding_history:
            if oid is not None and oid not in b.participants():
                continue
            if scope_id is not None and scope_id not in b.scopes:
                continue
            out.append(b)
        return tuple(out)

    def exists_in_scope(self, oid: OID, scope_id: str, t: int) -> bool:
        """Evaluates Ex_S(e, t) — domain membership D_S is necessary, not sufficient (Ch 3 §3.4)."""
        scope = self._scopes.get(scope_id)
        if scope is None:
            return False
        if oid not in self._entities:
            return False
        t_start, t_end = scope.time_window
        if t < t_start or (t_end is not None and t >= t_end):
            return False
        if scope.accessible_oids is not None and oid not in scope.accessible_oids:
            return False
        if scope.existence_predicate is not None:
            return bool(scope.existence_predicate(oid, t))
        return True

    def perceived_referents(self, scope_id: Optional[str] = None) -> Tuple[PerceivedReferent, ...]:
        if scope_id is None:
            return self._perceived
        return tuple(p for p in self._perceived if p.scope_id == scope_id)


class SOFKernel:
    """
    Minimal SOF v1 reference kernel enforcing Conf_E, Conf_B, Conf_S, Conf_O, Conf_H, Conf_M.

    Every state mutation MUST pass through commit_proposal() (the Morphism Gate, V-M2).
    """

    def __init__(self) -> None:
        self._entities: Dict[OID, Entity] = {}
        self._ever_issued_oids: set[OID] = set()  # Axiom 3 / V-I5: OIDs are never reused
        self._retired_oids: set[OID] = set()
        self._next_pk: int = 1

        self._signatures: Dict[str, BindingSignature] = {}
        self._bindings: Dict[str, Binding] = {}
        self._binding_history: List[Binding] = []  # Append-only BH (Prop 3.4, I-15)
        self._scopes: Dict[str, Scope] = {}
        self._perceived_referents: List[PerceivedReferent] = []
        self._event_log: List[MorphismEvent] = []
        self._current_time: int = 0

    # --- Structural registration (schema/scope declarations, non-ontological config) ---

    def register_signature(self, signature: BindingSignature) -> None:
        if not signature.roles:
            raise ConformanceViolation("Conf_B", f"Signature '{signature.name}' must declare at least one role.")
        self._signatures[signature.name] = signature

    def register_scope(self, scope: Scope) -> None:
        if not scope.scope_id:
            raise ConformanceViolation("Conf_S", "Scope ID cannot be empty.")
        self._scopes[scope.scope_id] = scope

    # --- Explicit guard against ungated direct mutation (V-M2) ---

    def direct_update_forbidden(self, *_args, **_kwargs) -> None:
        """Any direct UPDATE bypassing the Morphism Gate is a formal violation (V-M2)."""
        raise ConformanceViolation(
            "V-M2",
            "Direct state mutation is forbidden; all changes must enter commit_proposal() (Morphism Gate).",
        )

    # --- Read-only snapshot for Interpretation Phi (Theorem 5.2, 5.6) ---

    def read_only_view(self) -> ReadOnlyStateView:
        return ReadOnlyStateView(self)

    @property
    def event_log(self) -> Tuple[MorphismEvent, ...]:
        return tuple(self._event_log)

    @property
    def current_time(self) -> int:
        return self._current_time

    # --- The Morphism Gate: propose -> validate -> elevate -> apply -> log (Ch 9 §9.7) ---

    def commit_proposal(self, proposal: ProposedTransition) -> MorphismEvent:
        """
        Validates a ProposedTransition tau against Conf_E, Conf_B, Conf_S, Conf_O, Conf_M.
        Atomically applies on success; rejects and logs rejection on failure.
        """
        error = self._validate_proposal(proposal)
        if error is not None:
            code, reason = error
            ev = MorphismEvent(
                event_index=len(self._event_log),
                proposal=proposal,
                accepted=False,
                rejection_code=code,
                rejection_reason=reason,
                state_hash_after=self.state_hash(),
            )
            self._event_log.append(ev)
            return ev

        # Apply validated transition atomically
        self._apply_validated_proposal(proposal)
        ev = MorphismEvent(
            event_index=len(self._event_log),
            proposal=proposal,
            accepted=True,
            state_hash_after=self.state_hash(),
        )
        self._event_log.append(ev)
        return ev

    def _validate_proposal(self, proposal: ProposedTransition) -> Optional[Tuple[str, str]]:
        # 1. Temporal monotonicity of event log (V-H1)
        if proposal.timestamp < self._current_time:
            return ("V-H1", f"Non-monotonic timestamp {proposal.timestamp} < current {self._current_time}.")

        # Build tentative entity set to check BaseValid on target state O_{t+1}
        tentative_entities = dict(self._entities)
        tentative_issued = set(self._ever_issued_oids)

        # 2. Validate added entities (Conf_E, Axiom 3 / V-I5, Axiom 9)
        for ent in proposal.add_entities:
            if ent.oid in tentative_issued:
                return ("Conf_E", f"OID '{ent.oid.value}' already issued (violates injectivity / V-I5).")
            if ent.entity_class == EntityClass.EMERGENT:
                if not ent.emergent_basis:
                    return ("Conf_E", f"Emergent entity '{ent.oid.value}' requires non-empty basis.")
                if ent.oid in ent.emergent_basis:
                    return ("Axiom_9", f"Emergent entity '{ent.oid.value}' cannot be in its own basis (self-basis).")
                missing_basis = [b for b in ent.emergent_basis if b not in tentative_entities]
                if missing_basis:
                    return (
                        "Conf_E",
                        f"Emergent entity '{ent.oid.value}' references non-existent basis OIDs: {missing_basis}.",
                    )
            tentative_entities[ent.oid] = ent
            tentative_issued.add(ent.oid)

        # 3. Validate app_id updates (never changes OID — Identity Invariance)
        for oid, _new_app_ids in proposal.update_app_ids:
            if oid not in tentative_entities:
                return ("Conf_E", f"Cannot update app_ids for unknown OID '{oid.value}'.")

        # 4. Validate retired entities
        retire_set = set(proposal.retire_entity_oids)
        for oid in retire_set:
            if oid not in tentative_entities:
                return ("Conf_E", f"Cannot retire non-existent OID '{oid.value}'.")
            del tentative_entities[oid]

        # 5. Build tentative active binding set
        tentative_bindings = dict(self._bindings)
        for bid in proposal.terminate_binding_ids:
            if bid not in tentative_bindings:
                return ("Conf_B", f"Cannot terminate unknown binding '{bid}'.")
            del tentative_bindings[bid]

        # 6. Validate added bindings (Conf_B, BaseValid, Conf_S)
        for b in proposal.add_bindings:
            if b.binding_id in tentative_bindings:
                return ("Conf_B", f"Duplicate active binding_id '{b.binding_id}'.")
            sig = self._signatures.get(b.signature_name)
            if sig is None:
                return ("Conf_B", f"Unknown binding signature '{b.signature_name}'.")

            parts = b.participants()
            if len(parts) < 1:
                return ("Conf_B", f"Binding '{b.binding_id}' has empty Part(b) (violates |Part(b)| >= 1).")

            # Ghost-participant check (BaseValid)
            for p_oid in parts:
                if p_oid not in tentative_entities:
                    return (
                        "BaseValid",
                        f"Binding '{b.binding_id}' references ghost/non-existent participant '{p_oid.value}'.",
                    )

            # Role admissibility & cardinality
            for role, assigned in b.role_assignments.items():
                if role not in sig.roles:
                    return ("Conf_B", f"Unpermitted role '{role}' for signature '{sig.name}'.")
            for role, (min_c, max_c) in sig.cardinalities.items():
                count = len(b.role_assignments.get(role, frozenset()))
                if count < min_c or (max_c is not None and count > max_c):
                    return (
                        "Conf_B",
                        f"Cardinality violation on role '{role}' for '{sig.name}': got {count}, expected [{min_c}, {max_c}].",
                    )

            # Property key admissibility: K_req <= K_b <= K_all
            prop_keys = frozenset(b.properties.keys())
            if not sig.required_keys.issubset(prop_keys):
                missing = sig.required_keys - prop_keys
                return ("Conf_B", f"Binding '{b.binding_id}' missing required keys: {sorted(missing)}.")
            if sig.allowed_keys and not prop_keys.issubset(sig.allowed_keys | sig.required_keys):
                illegal = prop_keys - (sig.allowed_keys | sig.required_keys)
                return ("Conf_B", f"Binding '{b.binding_id}' has illegal property keys: {sorted(illegal)}.")

            # Scope admissibility (Conf_S)
            if not b.scopes:
                return ("Conf_S", f"Binding '{b.binding_id}' must declare at least one Scope.")
            for sid in b.scopes:
                if sid not in self._scopes:
                    return ("Conf_S", f"Binding '{b.binding_id}' references unregistered Scope '{sid}'.")

            tentative_bindings[b.binding_id] = b

        # 7. Participation-Cascade Invalidation check (Theorem 1.1 / BaseValid):
        #    No remaining active binding may reference a retired entity!
        for bid, b in tentative_bindings.items():
            for p_oid in b.participants():
                if p_oid not in tentative_entities:
                    return (
                        "BaseValid",
                        f"Active binding '{bid}' would reference retired/ghost entity '{p_oid.value}'.",
                    )

        # 8. Validate perceived referents (Audit C-7: perceiver must exist in E, label must NOT be promoted)
        for pr in proposal.add_perceived_referents:
            if pr.perceiver_oid not in tentative_entities:
                return ("Conf_E", f"PerceivedReferent perceiver '{pr.perceiver_oid.value}' does not exist in E.")
            if pr.scope_id not in self._scopes:
                return ("Conf_S", f"PerceivedReferent scope '{pr.scope_id}' is unregistered.")

        return None

    def _apply_validated_proposal(self, proposal: ProposedTransition) -> None:
        self._current_time = proposal.timestamp

        for ent in proposal.add_entities:
            stored = replace(ent, storage_pk=self._next_pk, created_at=proposal.timestamp)
            self._next_pk += 1
            self._entities[ent.oid] = stored
            self._ever_issued_oids.add(ent.oid)

        for oid, new_app_ids in proposal.update_app_ids:
            old = self._entities[oid]
            self._entities[oid] = replace(old, app_ids=new_app_ids)

        for bid in proposal.terminate_binding_ids:
            old_b = self._bindings.pop(bid)
            terminated = replace(old_b, valid_until=proposal.timestamp)
            # Append termination snapshot to history (BH is append-only, never erased)
            self._binding_history.append(terminated)

        for oid in proposal.retire_entity_oids:
            del self._entities[oid]
            self._retired_oids.add(oid)

        for b in proposal.add_bindings:
            self._bindings[b.binding_id] = b
            self._binding_history.append(b)

        for pr in proposal.add_perceived_referents:
            self._perceived_referents.append(pr)

    def state_hash(self) -> str:
        """Deterministic hash of current O_t for replay parity verification (V-H3)."""
        payload = {
            "t": self._current_time,
            "entities": sorted(
                (oid.value, e.entity_class.value, sorted(e.app_ids))
                for oid, e in self._entities.items()
            ),
            "bindings": sorted(
                (
                    b.binding_id,
                    b.signature_name,
                    sorted((r, sorted(o.value for o in oids)) for r, oids in b.role_assignments.items()),
                    sorted((k, str(v)) for k, v in b.properties.items()),
                    sorted(b.scopes),
                )
                for b in self._bindings.values()
            ),
            "perceived_count": len(self._perceived_referents),
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    def replay_and_verify_parity(self) -> bool:
        """Replays accepted MorphismEvents from O_empty and checks state hash parity (V-H3)."""
        fresh = SOFKernel()
        for sig in self._signatures.values():
            fresh.register_signature(sig)
        for sc in self._scopes.values():
            fresh.register_scope(sc)
        for ev in self._event_log:
            if ev.accepted:
                replayed = fresh.commit_proposal(ev.proposal)
                if not replayed.accepted or replayed.state_hash_after != ev.state_hash_after:
                    return False
        return fresh.state_hash() == self.state_hash()
