from dataclasses import replace
import pytest
from design_and_implement_ai_agent_architecture_assessment.contract import *
from design_and_implement_ai_agent_architecture_assessment.policy import validate_request
def test_required_finding_fields(request_factory):
 r=request_factory(); bad=replace(r.findings[0],owner="")
 with pytest.raises(ContractViolation): validate_request(replace(r,findings=(bad,)))
def test_unknown_surface_rejected(request_factory):
 with pytest.raises(ContractViolation): validate_request(replace(request_factory(),surfaces=("brain","made_up")))
def test_missing_evidence_rejected(request_factory):
 with pytest.raises(ContractViolation): validate_request(replace(request_factory(),evidence=()))
def test_generated_content_is_not_evidence(request_factory):
 r=request_factory(); ev=replace(r.evidence[0],source_kind="generated")
 with pytest.raises(ContractViolation): validate_request(replace(r,evidence=(ev,)))
def test_empty_correlation_rejected(request_factory):
 with pytest.raises(ContractViolation): validate_request(replace(request_factory(),correlation_id=" "))
