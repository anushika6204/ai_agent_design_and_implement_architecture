from dataclasses import replace
from design_and_implement_ai_agent_architecture_assessment.core import assess
from design_and_implement_ai_agent_architecture_assessment.contract import Severity, AssessmentStatus
def test_normal_assessment_completes(request_factory):
 result=assess(request_factory())
 assert result.status == AssessmentStatus.COMPLETED and result.readiness_score == 60
 assert result.correlation_id == "tc-001" and result.finding_count == 1
def test_critical_finding_blocks_even_with_score(request_factory):
 result=assess(request_factory(Severity.CRITICAL))
 assert result.release_blocked and result.status == AssessmentStatus.BLOCKED and result.readiness_score == 0
def test_no_findings_scores_100(request_factory):
 r=request_factory(); result=assess(replace(r,findings=()))
 assert result.readiness_score == 100 and result.status == AssessmentStatus.COMPLETED
def test_full_surface_inventory(request_factory):
 assert len(assess(request_factory()).assessed_surfaces) == 9
