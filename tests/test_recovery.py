import pytest
from design_and_implement_ai_agent_architecture_assessment.state import StateMachine, RunState
from design_and_implement_ai_agent_architecture_assessment.contract import AssessmentStatus
from design_and_implement_ai_agent_architecture_assessment.recovery import recovery_action
def test_state_transition_rejects_skipping_validation():
 m=StateMachine()
 with pytest.raises(ValueError): m.transition(RunState.COMPLETED)
def test_terminal_state_cannot_be_reopened():
 m=StateMachine(); m.transition(RunState.VALIDATED); m.transition(RunState.COMPLETED)
 with pytest.raises(ValueError): m.transition(RunState.VALIDATED)
def test_blocked_recovery_is_explicit():
 assert "Stop release" in recovery_action(AssessmentStatus.BLOCKED)
def test_completed_recovery_is_explicit():
 assert "hardening backlog" in recovery_action(AssessmentStatus.COMPLETED)
