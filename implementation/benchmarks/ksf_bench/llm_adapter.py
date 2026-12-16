"""Pluggable LLM Adapter for KSF-Bench (Local HuggingFace 4-bit + Mock Replay)."""

from __future__ import annotations

import glob
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class LLMResponse:
    text: str
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int


def resolve_qwen7b_local_path() -> str:
    """Resolves local cached Qwen2.5-7B-Instruct snapshot under /mnt/storage/AI/HuggingFace."""
    pattern = "/mnt/storage/AI/HuggingFace/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/*"
    matches = sorted(glob.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No local snapshot found matching {pattern}")
    return matches[-1]


def extract_json_object(text: str) -> Optional[Dict[str, Any]]:
    """Robustly extracts the first JSON object from an LLM response."""
    # Try fenced ```json ... ``` first
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    candidates = [m.group(1)] if m else []
    # Also scan balanced braces
    start = text.find("{")
    if start != -1:
        depth = 0
        for idx in range(start, len(text)):
            if text[idx] == "{":
                depth += 1
            elif text[idx] == "}":
                depth -= 1
                if depth == 0:
                    candidates.append(text[start : idx + 1])
                    break
    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


class LocalHF4BitAdapter:
    """Loads a local HuggingFace CausalLM in 4-bit NF4 on CUDA (RTX 4060 8 GB compatible)."""

    def __init__(self, model_path: str, max_new_tokens: int = 160) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        self.model_path = model_path
        self.max_new_tokens = max_new_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            quantization_config=bnb_config,
            device_map="auto",
            local_files_only=True,
        )
        self.model.eval()
        self._torch = torch

    def generate(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        prompt_text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer([prompt_text], return_tensors="pt").to(self.model.device)
        prompt_len = int(inputs["input_ids"].shape[1])

        t0 = time.perf_counter()
        with self._torch.no_grad():
            out_ids = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        latency_ms = (time.perf_counter() - t0) * 1000.0
        gen_ids = out_ids[0][prompt_len:]
        text = self.tokenizer.decode(gen_ids, skip_special_tokens=True).strip()
        return LLMResponse(
            text=text,
            latency_ms=round(latency_ms, 2),
            prompt_tokens=prompt_len,
            completion_tokens=int(len(gen_ids)),
        )
