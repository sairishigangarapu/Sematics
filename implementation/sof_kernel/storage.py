"""Durable SQLite Persistence Layer for SOFKernel (Phase 1, Ch 9 §9.6 & V-H3 Replay Parity)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from .kernel import SOFKernel
from .types import (
    OID,
    Binding,
    BindingSignature,
    Entity,
    EntityClass,
    MorphismEvent,
    PerceivedReferent,
    ProposedTransition,
    Scope,
    ScopeKind,
    ScopeMode,
)


def _serialize_proposal(p: ProposedTransition) -> str:
    return json.dumps(
        {
            "proposal_id": p.proposal_id,
            "timestamp": p.timestamp,
            "add_entities": [
                {
                    "oid": e.oid.value,
                    "entity_class": e.entity_class.value,
                    "app_ids": sorted(e.app_ids),
                    "emergent_basis": sorted(o.value for o in e.emergent_basis),
                }
                for e in p.add_entities
            ],
            "retire_entity_oids": [o.value for o in p.retire_entity_oids],
            "update_app_ids": [[o.value, sorted(a)] for o, a in p.update_app_ids],
            "add_bindings": [
                {
                    "binding_id": b.binding_id,
                    "signature_name": b.signature_name,
                    "role_assignments": {r: sorted(o.value for o in oids) for r, oids in b.role_assignments.items()},
                    "properties": b.properties,
                    "scopes": sorted(b.scopes),
                    "valid_from": b.valid_from,
                    "valid_until": b.valid_until,
                    "source_authority": b.source_authority,
                }
                for b in p.add_bindings
            ],
            "terminate_binding_ids": list(p.terminate_binding_ids),
            "add_perceived_referents": [
                {
                    "perceiver_oid": pr.perceiver_oid.value,
                    "binding_id": pr.binding_id,
                    "label": pr.label,
                    "scope_id": pr.scope_id,
                    "recorded_at": pr.recorded_at,
                    "source_note": pr.source_note,
                }
                for pr in p.add_perceived_referents
            ],
            "source_actor": p.source_actor,
            "reason": p.reason,
        },
        sort_keys=True,
    )


def _deserialize_proposal(raw: str) -> ProposedTransition:
    d = json.loads(raw)
    return ProposedTransition(
        proposal_id=d["proposal_id"],
        timestamp=int(d["timestamp"]),
        add_entities=tuple(
            Entity(
                oid=OID(e["oid"]),
                entity_class=EntityClass(e["entity_class"]),
                app_ids=frozenset(e["app_ids"]),
                emergent_basis=frozenset(OID(x) for x in e["emergent_basis"]),
            )
            for e in d["add_entities"]
        ),
        retire_entity_oids=tuple(OID(x) for x in d["retire_entity_oids"]),
        update_app_ids=tuple((OID(o), frozenset(a)) for o, a in d["update_app_ids"]),
        add_bindings=tuple(
            Binding(
                binding_id=b["binding_id"],
                signature_name=b["signature_name"],
                role_assignments={r: frozenset(OID(x) for x in oids) for r, oids in b["role_assignments"].items()},
                properties=b["properties"],
                scopes=frozenset(b["scopes"]),
                valid_from=int(b["valid_from"]),
                valid_until=b["valid_until"],
                source_authority=b["source_authority"],
            )
            for b in d["add_bindings"]
        ),
        terminate_binding_ids=tuple(d["terminate_binding_ids"]),
        add_perceived_referents=tuple(
            PerceivedReferent(
                perceiver_oid=OID(pr["perceiver_oid"]),
                binding_id=pr["binding_id"],
                label=pr["label"],
                scope_id=pr["scope_id"],
                recorded_at=int(pr["recorded_at"]),
                source_note=pr["source_note"],
            )
            for pr in d["add_perceived_referents"]
        ),
        source_actor=d["source_actor"],
        reason=d["reason"],
    )


class SQLiteSOFStore:
    """
    Append-only SQLite event-sourced backing store for SOFKernel.
    Persists scopes, binding signatures, and every MorphismEvent (accepted & rejected),
    replaying on load to guarantee V-H3 state-hash parity across restarts.
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        if db_path != ":memory:":
            self._conn.execute("PRAGMA journal_mode = WAL")
        self._init_schema()
        self.kernel = SOFKernel()
        self._replay_from_disk()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS scopes (
                scope_id TEXT PRIMARY KEY,
                kind TEXT NOT NULL,
                mode TEXT NOT NULL,
                t_start INTEGER NOT NULL,
                t_end INTEGER
            );
            CREATE TABLE IF NOT EXISTS signatures (
                name TEXT PRIMARY KEY,
                roles_json TEXT NOT NULL,
                cardinalities_json TEXT NOT NULL,
                required_keys_json TEXT NOT NULL,
                allowed_keys_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS morphism_events (
                event_index INTEGER PRIMARY KEY,
                proposal_json TEXT NOT NULL,
                accepted INTEGER NOT NULL,
                rejection_code TEXT,
                rejection_reason TEXT,
                state_hash_after TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def _replay_from_disk(self) -> None:
        # 1. Load scopes
        for scope_id, kind, mode, t_start, t_end in self._conn.execute(
            "SELECT scope_id, kind, mode, t_start, t_end FROM scopes"
        ).fetchall():
            self.kernel.register_scope(
                Scope(
                    scope_id=scope_id,
                    kind=ScopeKind(kind),
                    mode=ScopeMode(mode),
                    time_window=(t_start, t_end),
                )
            )
        # 2. Load signatures
        for name, roles_j, cards_j, req_j, allow_j in self._conn.execute(
            "SELECT name, roles_json, cardinalities_json, required_keys_json, allowed_keys_json FROM signatures"
        ).fetchall():
            cards_raw = json.loads(cards_j)
            self.kernel.register_signature(
                BindingSignature(
                    name=name,
                    roles=frozenset(json.loads(roles_j)),
                    cardinalities={k: (int(v[0]), v[1]) for k, v in cards_raw.items()},
                    required_keys=frozenset(json.loads(req_j)),
                    allowed_keys=frozenset(json.loads(allow_j)),
                )
            )
        # 3. Replay all persisted events and verify V-H3 hash parity
        rows = self._conn.execute(
            "SELECT event_index, proposal_json, accepted, state_hash_after FROM morphism_events ORDER BY event_index ASC"
        ).fetchall()
        for idx, prop_json, accepted_int, expected_hash in rows:
            prop = _deserialize_proposal(prop_json)
            ev = self.kernel.commit_proposal(prop)
            if bool(accepted_int) != ev.accepted or ev.state_hash_after != expected_hash:
                raise RuntimeError(
                    f"[V-H3] Replay parity mismatch at event {idx}: expected hash {expected_hash}, got {ev.state_hash_after}"
                )

    def register_scope(self, scope: Scope) -> None:
        self.kernel.register_scope(scope)
        self._conn.execute(
            "INSERT OR REPLACE INTO scopes (scope_id, kind, mode, t_start, t_end) VALUES (?, ?, ?, ?, ?)",
            (scope.scope_id, scope.kind.value, scope.mode.value, scope.time_window[0], scope.time_window[1]),
        )
        self._conn.commit()

    def register_signature(self, sig: BindingSignature) -> None:
        self.kernel.register_signature(sig)
        self._conn.execute(
            "INSERT OR REPLACE INTO signatures (name, roles_json, cardinalities_json, required_keys_json, allowed_keys_json) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                sig.name,
                json.dumps(sorted(sig.roles)),
                json.dumps({k: [v[0], v[1]] for k, v in sig.cardinalities.items()}),
                json.dumps(sorted(sig.required_keys)),
                json.dumps(sorted(sig.allowed_keys)),
            ),
        )
        self._conn.commit()

    def commit_proposal(self, proposal: ProposedTransition) -> MorphismEvent:
        ev = self.kernel.commit_proposal(proposal)
        self._conn.execute(
            "INSERT INTO morphism_events (event_index, proposal_json, accepted, rejection_code, rejection_reason, state_hash_after) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                ev.event_index,
                _serialize_proposal(ev.proposal),
                1 if ev.accepted else 0,
                ev.rejection_code,
                ev.rejection_reason,
                ev.state_hash_after,
            ),
        )
        self._conn.commit()
        return ev

    def close(self) -> None:
        self._conn.close()
