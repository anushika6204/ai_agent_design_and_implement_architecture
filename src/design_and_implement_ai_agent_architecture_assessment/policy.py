from __future__ import annotations
from dataclasses import dataclass
from .contract import Actor, AssessmentRequest, ContractViolation, REQUIRED_SURFACES

@dataclass(frozen=True)
class Limits:
    max_turns: int = 3
    max_steps: int = 20
    max_retries: int = 2
    max_plan_revisions: int = 3
    max_tool_calls: int = 10
    max_output_chars: int = 12000
    max_cost_units: int = 100
    max_evidence_age: int = 86400

def authorize(actor: Actor) -> None:
    if actor.role not in {"assessor", "admin"} or "architecture:assess" not in actor.scopes:
        raise PermissionError("assessment denied: role or scope is insufficient")

def validate_request(request: AssessmentRequest, limits: Limits = Limits()) -> None:
    if not request.correlation_id.strip():
        raise ContractViolation("correlation_id is required")
    if not request.surfaces or len(set(request.surfaces)) != len(request.surfaces):
        raise ContractViolation("surfaces must be non-empty and unique")
    unknown = set(request.surfaces) - REQUIRED_SURFACES
    if unknown:
        raise ContractViolation(f"unknown architecture surfaces: {sorted(unknown)}")
    if request.requested_steps < 0 or request.requested_steps > limits.max_steps:
        raise ContractViolation("step budget exceeded")
    if request.requested_tool_calls < 0 or request.requested_tool_calls > limits.max_tool_calls:
        raise ContractViolation("tool-call budget exceeded")
    if len(request.findings) > 100 or len(request.evidence) > 200:
        raise ContractViolation("assessment input size limit exceeded")
    ids = [e.evidence_id for e in request.evidence]
    if len(ids) != len(set(ids)):
        raise ContractViolation("duplicate evidence IDs")
    evidence_by_id = {e.evidence_id: e for e in request.evidence}
    finding_ids = [f.finding_id for f in request.findings]
    if len(finding_ids) != len(set(finding_ids)):
        raise ContractViolation("duplicate finding IDs")
    for finding in request.findings:
        required = (finding.finding_id, finding.title, finding.impact, finding.owner, finding.recommendation, finding.verification_test, finding.evidence_id)
        if any(not str(value).strip() for value in required):
            raise ContractViolation("every finding requires evidence, impact, owner, recommendation, and verification test")
        evidence = evidence_by_id.get(finding.evidence_id)
        if evidence is None:
            raise ContractViolation(f"missing evidence for finding {finding.finding_id}")
        if evidence.source_kind == "generated":
            raise ContractViolation("generated content cannot be independent evidence")
        if evidence.observed_at > request.evaluated_at or request.evaluated_at - evidence.observed_at > limits.max_evidence_age:
            raise ContractViolation("stale or future-dated evidence")
        if evidence.correlation_id != request.correlation_id:
            raise ContractViolation("evidence correlation ID mismatch")
        if not evidence.redacted:
            raise ContractViolation("unredacted evidence is not accepted")
