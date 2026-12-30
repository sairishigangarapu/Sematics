"""
Structured-Output LLM Ingestion Adapters (Phi_ingest) for SOF v0.2.0.

Zero external dependencies (uses stdlib urllib.request). Supports:
  - OpenAICompatibleExtractor (OpenAI, Ollama /v1, vLLM, Gemini OpenAI-compat, Groq, Together)
  - AnthropicExtractor (Anthropic Messages API)
  - CallableExtractor (custom local HF / test / mock callables)

All extractors are strictly READ-ONLY (Theorem 5.6): they emit structured ExtractedClaims
that are routed through SOF's Morphism Gate (PerceivedReferent quarantine + Conf_B/Conf_S).
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Protocol, Sequence, Tuple, Union

CLAIMS_JSON_SCHEMA: Dict[str, Any] = {
    "name": "sof_extracted_claims",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {
            "claims": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string"},
                        "predicate": {"type": "string"},
                        "value": {"type": ["string", "number", "boolean"]},
                    },
                    "required": ["target", "predicate", "value"],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["claims"],
        "additionalProperties": False,
    },
}

DEFAULT_INGEST_SYSTEM_PROMPT = (
    "You are a read-only structured claim extractor (Phi_ingest) for a formal semantic ontology. "
    "Extract explicit policy, configuration, or dependency claims from the text as JSON ONLY:\n"
    '{"claims": [{"target": "<entity/service/package name>", "predicate": "<attribute_key>", "value": "<value>"}]}\n'
    "Rules:\n"
    "1. Never invent entities or policies not mentioned in the text.\n"
    "2. If no explicit claim is present, return {\"claims\": []}.\n"
    "3. Return ONLY valid JSON with no extra prose."
)


@dataclass(frozen=True)
class ExtractedClaim:
    target: str
    predicate: str
    value: Any


@dataclass(frozen=True)
class IngestResult:
    claims_extracted: Tuple[ExtractedClaim, ...]
    committed_binding_ids: Tuple[str, ...]
    quarantined_labels: Tuple[str, ...]
    rejected_count: int
    raw_output: str


class ClaimExtractor(Protocol):
    """Read-only typed Phi_ingest extractor protocol."""

    def extract(
        self,
        text: str,
        known_entities: Sequence[str] = (),
        predicate_hints: Sequence[str] = (),
    ) -> Tuple[List[ExtractedClaim], str]: ...


def parse_claims_json(raw_text: str) -> List[ExtractedClaim]:
    """Robustly extracts a `claims` list from raw LLM JSON output."""
    candidates: List[str] = []
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw_text, flags=re.DOTALL)
    if m:
        candidates.append(m.group(1))
    start = raw_text.find("{")
    if start != -1:
        depth = 0
        for i in range(start, len(raw_text)):
            if raw_text[i] == "{":
                depth += 1
            elif raw_text[i] == "}":
                depth -= 1
                if depth == 0:
                    candidates.append(raw_text[start : i + 1])
                    break
    for cand in candidates:
        try:
            obj = json.loads(cand)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("claims"), list):
            out: List[ExtractedClaim] = []
            for item in obj["claims"]:
                if not isinstance(item, dict):
                    continue
                target = str(item.get("target", "")).strip().strip("`")
                pred = str(item.get("predicate", "")).strip().strip("`")
                val = item.get("value")
                if target and pred and val is not None:
                    if isinstance(val, str):
                        val = val.strip().strip("`")
                    out.append(ExtractedClaim(target=target, predicate=pred, value=val))
            return out
    return []


def _build_user_prompt(text: str, known_entities: Sequence[str], predicate_hints: Sequence[str]) -> str:
    parts = []
    if known_entities:
        parts.append(f"Known registered entities (for canonical naming, do not force a match if text names something else): {list(known_entities)}")
    if predicate_hints:
        parts.append(f"Preferred predicate keys: {list(predicate_hints)}")
    parts.append(f"Document:\n{text}")
    return "\n\n".join(parts)


class CallableExtractor:
    """Wraps any local Python / HuggingFace / test callable `(system_prompt, user_prompt) -> str | dict`."""

    def __init__(self, fn: Callable[[str, str], Union[str, Dict[str, Any]]]) -> None:
        self._fn = fn

    def extract(
        self,
        text: str,
        known_entities: Sequence[str] = (),
        predicate_hints: Sequence[str] = (),
    ) -> Tuple[List[ExtractedClaim], str]:
        usr = _build_user_prompt(text, known_entities, predicate_hints)
        res = self._fn(DEFAULT_INGEST_SYSTEM_PROMPT, usr)
        raw = json.dumps(res) if isinstance(res, dict) else str(res)
        return parse_claims_json(raw), raw


class OpenAICompatibleExtractor:
    """
    Zero-dependency OpenAI-compatible structured-output extractor.
    Works with OpenAI, Ollama (`http://localhost:11434/v1`), vLLM, Groq, Together,
    OpenRouter, and Gemini's OpenAI-compatible endpoint.
    """

    def __init__(
        self,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        api_key: Optional[str] = None,
        use_strict_schema: bool = True,
        timeout_sec: float = 30.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key if api_key is not None else os.environ.get("OPENAI_API_KEY", "")
        self.use_strict_schema = use_strict_schema
        self.timeout_sec = timeout_sec

    def extract(
        self,
        text: str,
        known_entities: Sequence[str] = (),
        predicate_hints: Sequence[str] = (),
    ) -> Tuple[List[ExtractedClaim], str]:
        usr = _build_user_prompt(text, known_entities, predicate_hints)
        body: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": DEFAULT_INGEST_SYSTEM_PROMPT},
                {"role": "user", "content": usr},
            ],
            "response_format": (
                {"type": "json_schema", "json_schema": CLAIMS_JSON_SCHEMA}
                if self.use_strict_schema
                else {"type": "json_object"}
            ),
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        return parse_claims_json(content), content


class AnthropicExtractor:
    """Zero-dependency Anthropic Messages API extractor using native tool-schema enforcement."""

    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        api_key: Optional[str] = None,
        timeout_sec: float = 30.0,
    ) -> None:
        self.model = model
        self.api_key = api_key if api_key is not None else os.environ.get("ANTHROPIC_API_KEY", "")
        self.timeout_sec = timeout_sec

    def extract(
        self,
        text: str,
        known_entities: Sequence[str] = (),
        predicate_hints: Sequence[str] = (),
    ) -> Tuple[List[ExtractedClaim], str]:
        usr = _build_user_prompt(text, known_entities, predicate_hints)
        body: Dict[str, Any] = {
            "model": self.model,
            "max_tokens": 512,
            "temperature": 0.0,
            "system": DEFAULT_INGEST_SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": usr}],
            "tools": [
                {
                    "name": "submit_claims",
                    "description": "Submit extracted semantic claims.",
                    "input_schema": CLAIMS_JSON_SCHEMA["schema"],
                }
            ],
            "tool_choice": {"type": "tool", "name": "submit_claims"},
        }
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        for block in payload.get("content", []):
            if block.get("type") == "tool_use" and block.get("name") == "submit_claims":
                raw = json.dumps(block.get("input", {}))
                return parse_claims_json(raw), raw
        raw = json.dumps(payload)
        return parse_claims_json(raw), raw
