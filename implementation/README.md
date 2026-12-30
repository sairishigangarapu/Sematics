# `sof-kernel` (v0.2.0) — Developer SDK, Structured LLM Ingestion & MCP Guardrail Proxy

Zero-dependency Python 3.10+ implementation of the **SOF v1 Minimal Semantic Kernel** ([alphaXiv paper](https://www.alphaxiv.org/abs/2612.formal-semantic-kernel-ai-factories)) designed for real production LLMs and agent frameworks:

- **Durable SQLite Event-Sourced Store** (`SQLiteSOFStore`) with WAL mode and `V-H3` replay parity.
- **Architectural Enforcement (`@sof.gate` + `sof-mcp-proxy`)** — puts SOF *in the execution path* so models cannot bypass guardrails.
- **Self-Correcting MCP Server (`sof-mcp`)** — 9 tools including `sof_list_scopes`, `sof_list_schemas`, `sof_list_entities`, and structured `next_step` recovery hints on every block.
- **Built-In Structured LLM Ingestion (`sof.ingest_text`)** — zero-dep adapters for OpenAI, Ollama, vLLM, Gemini OpenAI-compat, and Anthropic (`OpenAICompatibleExtractor`, `AnthropicExtractor`, `CallableExtractor`).
- **2-Minute Onboarding (`sof init`) & Framework Adapters** — `SOFGuardNode` (LangGraph) and `SOFOpenAIToolRouter` (OpenAI / Ollama / Anthropic tool loops) + runnable scripts in `examples/`.

## Install
```bash
pip install sof-kernel
# or editable from source:
pip install -e ./implementation
```

## 2-Minute Quickstart (`sof init`)
```bash
sof init ./my-factory
sof demo
```

## Architectural Enforcement via `sof-mcp-proxy`
Wrap *any* downstream stdio MCP server (GitHub, Postgres, Shell, Slack) so every `tools/call` must clear SOF before forwarding:
```bash
sof-mcp-proxy --config sof.json --default-policy deny_unlisted -- python3 my_downstream_mcp.py
```

## Structured LLM Ingestion (`sof.ingest_text`)
```python
from sof_kernel import SOF, OpenAICompatibleExtractor

sof = SOF("factory.db")
sof.register_entity("payments-api")
extractor = OpenAICompatibleExtractor(model="qwen2.5:7b", base_url="http://localhost:11434/v1")
res = sof.ingest_text(
    "Security SOP-12: payments-api must enforce mTLS in production.",
    scope="S_Prod",
    authority="SECURITY_SOP",
    extractor=extractor,
)
```

## Running Tests & Examples
```bash
PYTHONPATH=implementation pytest -v implementation/tests/
PYTHONPATH=implementation python3 implementation/examples/01_openai_ollama_guarded_agent.py
PYTHONPATH=implementation python3 implementation/examples/02_langgraph_guard_node.py
PYTHONPATH=implementation python3 implementation/examples/03_mcp_proxy_eim1_demo.py
```
