from __future__ import annotations
from .contract import AssessmentRequest, AssessmentResult, AssessmentStatus, Severity, WEIGHTS
from .policy import Limits, authorize, validate_request
from .state import StateMachine, RunState
from .recovery import recovery_action

def assess(request: AssessmentRequest, limits: Limits = Limits()) -> AssessmentResult:
    """Deterministic trust boundary: authorize and validate before scoring."""
    machine = StateMachine()
    authorize(request.actor)
    validate_request(request, limits)
    machine.transition(RunState.VALIDATED)
    critical = any(f.severity == Severity.CRITICAL for f in request.findings)
    score = min((WEIGHTS[f.severity] for f in request.findings), default=100)
    status = AssessmentStatus.BLOCKED if critical else AssessmentStatus.COMPLETED
    machine.transition(RunState.BLOCKED if critical else RunState.COMPLETED)
    return AssessmentResult(correlation_id=request.correlation_id, status=status, readiness_score=score, release_blocked=critical, finding_count=len(request.findings), invalid_findings=0, assessed_surfaces=tuple(sorted(request.surfaces)), metrics={"evidence_count": len(request.evidence), "finding_count": len(request.findings), "steps_used": request.requested_steps, "tool_calls_used": request.requested_tool_calls, "readiness_score": score}, next_action=recovery_action(status))
