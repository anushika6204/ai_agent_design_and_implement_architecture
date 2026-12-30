from design_and_implement_ai_agent_architecture_assessment.evidence import redact
def test_secret_redaction():
 value=redact("api_key=abc123 Bearer xyz987 password: open-sesame")
 assert "abc123" not in value and "xyz987" not in value and "open-sesame" not in value
def test_regression_generated_evidence_cannot_self_confirm(request_factory):
 from dataclasses import replace
 import pytest
 from design_and_implement_ai_agent_architecture_assessment.core import assess
 from design_and_implement_ai_agent_architecture_assessment.contract import ContractViolation
 r=request_factory(); generated=replace(r.evidence[0],source_kind="generated")
 with pytest.raises(ContractViolation): assess(replace(r,evidence=(generated,)))
