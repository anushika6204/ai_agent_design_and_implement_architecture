from .contract import AssessmentStatus
def recovery_action(status: AssessmentStatus) -> str:
    return {AssessmentStatus.COMPLETED: "Review the prioritized hardening backlog before release.", AssessmentStatus.BLOCKED: "Stop release; assign an owner to each critical finding and rerun its verification test.", AssessmentStatus.UNRESOLVED: "Collect independent, current evidence and rerun the assessment.", AssessmentStatus.FAILED: "Inspect the redacted trace, correct the input or policy failure, then rerun."}[status]
