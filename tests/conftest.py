import pytest
from design_and_implement_ai_agent_architecture_assessment.contract import *
@pytest.fixture
def request_factory():
 def make(severity=Severity.MEDIUM, **kw):
  cid=kw.get("correlation_id","tc-001")
  ev=Evidence("EV-1","test","test://independent",1000,cid,True)
  finding=Finding("F-1",severity,"Sample finding","EV-1","Impact described","owner-1","Mitigate risk","test_finding_regression")
  actor=Actor("reviewer","assessor",frozenset({"architecture:assess"}))
  return AssessmentRequest(cid,actor,tuple(REQUIRED_SURFACES),(finding,), (ev,),1001,kw.get("requested_steps",1),kw.get("requested_tool_calls",0))
 return make
