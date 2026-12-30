from dataclasses import replace
import pytest
from design_and_implement_ai_agent_architecture_assessment.core import assess
from design_and_implement_ai_agent_architecture_assessment.contract import Actor, ContractViolation
def test_unauthorized_actor_is_denied(request_factory):
 r=request_factory(); bad=replace(r,actor=Actor("guest","viewer",frozenset()))
 with pytest.raises(PermissionError): assess(bad)
def test_wrong_scope_is_denied(request_factory):
 r=request_factory(); bad=replace(r,actor=Actor("a","assessor",frozenset({"read-only"})))
 with pytest.raises(PermissionError): assess(bad)
def test_malformed_duplicate_evidence_rejected(request_factory):
 r=request_factory(); duplicate=replace(r,evidence=(r.evidence[0],r.evidence[0]))
 with pytest.raises(ContractViolation): assess(duplicate)
def test_stale_evidence_rejected(request_factory):
 r=request_factory(); old=replace(r.evidence[0],observed_at=r.evaluated_at-86401)
 with pytest.raises(ContractViolation): assess(replace(r,evidence=(old,)))
def test_future_evidence_rejected(request_factory):
 r=request_factory(); future=replace(r.evidence[0],observed_at=99999)
 with pytest.raises(ContractViolation): assess(replace(r,evidence=(future,)))
def test_over_budget_steps_rejected(request_factory):
 with pytest.raises(ContractViolation): assess(request_factory(requested_steps=21))
def test_over_budget_tool_calls_rejected(request_factory):
 with pytest.raises(ContractViolation): assess(request_factory(requested_tool_calls=11))
def test_mismatched_correlation_rejected(request_factory):
 r=request_factory(); ev=replace(r.evidence[0],correlation_id="other")
 with pytest.raises(ContractViolation): assess(replace(r,evidence=(ev,)))
def test_unredacted_evidence_rejected(request_factory):
 r=request_factory(); ev=replace(r.evidence[0],redacted=False)
 with pytest.raises(ContractViolation): assess(replace(r,evidence=(ev,)))
