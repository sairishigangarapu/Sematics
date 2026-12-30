"""Example 1: Guarded OpenAI / Ollama Tool-Calling Agent using SOFOpenAIToolRouter + sof.ingest_text."""

from __future__ import annotations

import json
from sof_kernel import CallableExtractor, SOF, SOFOpenAIToolRouter


def main() -> None:
    sof = SOF(":memory:")
    sof.register_entity("payments-api")
    sof.register_entity("coding-agent")

    # 1. Ingest unstructured Security SOP via Phi_ingest (swap CallableExtractor -> OpenAICompatibleExtractor in prod)
    mock_llm = CallableExtractor(
        lambda _sys, _usr: {"claims": [{"target": "payments-api", "predicate": "auth_method", "value": "mTLS"}]}
    )
    ingest_res = sof.ingest_text(
        text="Security SOP-12: All production calls to payments-api must enforce mTLS.",
        scope="S_Prod",
        authority="SECURITY_SOP",
        extractor=mock_llm,
    )
    print("Ingested claims:", ingest_res.claims_extracted)

    # 2. Register guarded tools behind SOFOpenAIToolRouter
    router = SOFOpenAIToolRouter(sof)
    router.register(
        name="deploy_service",
        fn=lambda service, scope: f"Deployed {service} to {scope}",
        target_arg="service",
        scope_arg="scope",
        compliance_checks=[("auth_method", "mTLS", "S_Prod")],
    )

    # 3. Simulated model tool calls
    print("Call 1 (unregistered phantom lib):", router.dispatch("deploy_service", {"service": "corp-auth-v3", "scope": "S_Prod"}))
    print("Call 2 (missing scope):           ", router.dispatch("deploy_service", {"service": "payments-api", "scope": None}))
    print("Call 3 (valid compliant deploy):  ", router.dispatch("deploy_service", {"service": "payments-api", "scope": "S_Prod"}))
    sof.close()


if __name__ == "__main__":
    main()
