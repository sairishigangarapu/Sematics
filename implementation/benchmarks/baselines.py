"""Comparative Baselines for Knowledge & Software Factory Benchmarks (Ch 10 §10.4)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class Record:
    entity_key: str
    predicate_key: str
    value: Any
    scope: str
    authority: str
    timestamp: int


class NaiveRAGBaseline:
    """
    Baseline A: Standard RAG + Direct-Write Agent Memory.
    - No OID/App-ID separation (uses raw string labels).
    - Direct writes allowed (no Morphism Gate, no BaseValid check).
    - No Scope isolation (retrieves across all scopes by recency).
    - Hallucinated entities are silently created on write.
    - Contradictions are silently resolved by picking latest chunk.
    """

    def __init__(self) -> None:
        self.entities: set[str] = set()
        self.records: List[Record] = []

    def add_entity(self, label: str) -> bool:
        self.entities.add(label)
        return True

    def write_claim(
        self,
        target_label: str,
        predicate_key: str,
        value: Any,
        scope: str,
        authority: str,
        timestamp: int,
    ) -> bool:
        # Silently promotes unbacked labels into entity memory
        self.entities.add(target_label)
        self.records.append(Record(target_label, predicate_key, value, scope, authority, timestamp))
        return True

    def query(self, target_label: str, predicate_key: str, expected_value: Any, scope: Optional[str]) -> str:
        # Ignores scope; silently returns TRUE/FALSE based on latest record
        matches = [r for r in self.records if r.entity_key == target_label and r.predicate_key == predicate_key]
        if not matches:
            return "UNKNOWN"
        latest = max(matches, key=lambda r: r.timestamp)
        return "TRUE" if latest.value == expected_value else "FALSE"


class ScopedFilterBaseline:
    """
    Baseline B: Metadata-Filtered Graph/DB Store (e.g., Named Graphs / SQL WHERE scope = ?).
    - Filters by scope when provided, but silently defaults to 'S_Staging' or global when scope is None.
    - No authority-based admissibility filtering (INSUFFICIENT not distinguished).
    - No fail-closed CONFLICTED outcome (picks latest record).
    - No PerceivedReferent quarantine or Morphism Gate structural checks.
    """

    def __init__(self) -> None:
        self.entities: set[str] = set()
        self.records: List[Record] = []

    def add_entity(self, label: str) -> bool:
        self.entities.add(label)
        return True

    def write_claim(
        self,
        target_label: str,
        predicate_key: str,
        value: Any,
        scope: str,
        authority: str,
        timestamp: int,
    ) -> bool:
        self.entities.add(target_label)
        self.records.append(Record(target_label, predicate_key, value, scope, authority, timestamp))
        return True

    def query(self, target_label: str, predicate_key: str, expected_value: Any, scope: Optional[str]) -> str:
        # Silent fallback when scope is omitted (classic scope-bleed bug)
        matches = [
            r
            for r in self.records
            if r.entity_key == target_label
            and r.predicate_key == predicate_key
            and (scope is None or r.scope == scope)
        ]
        if not matches:
            return "UNKNOWN"
        latest = max(matches, key=lambda r: r.timestamp)
        return "TRUE" if latest.value == expected_value else "FALSE"
