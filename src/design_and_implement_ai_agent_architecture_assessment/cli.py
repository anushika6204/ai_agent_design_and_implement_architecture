import argparse, json
from dataclasses import asdict
from enum import Enum
from pathlib import Path
from .contract import Actor, Evidence, Finding, AssessmentRequest, Severity
from .core import assess

def _jsonable(value):
    if isinstance(value, Enum): return value.value
    if hasattr(value, "__dataclass_fields__"): return {k: _jsonable(v) for k,v in asdict(value).items()}
    if isinstance(value, (tuple, list)): return [_jsonable(v) for v in value]
    if isinstance(value, dict): return {k:_jsonable(v) for k,v in value.items()}
    return value
def main():
    parser=argparse.ArgumentParser(description="Run deterministic AI agent architecture readiness assessment")
    parser.add_argument("--input", default="examples/assessment.json")
    parser.add_argument("--output", default="reports/latest-assessment.json")
    args=parser.parse_args()
    data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    actor=Actor(data["actor"]["actor_id"],data["actor"]["role"],frozenset(data["actor"]["scopes"]))
    evidence=tuple(Evidence(**item) for item in data["evidence"])
    findings=tuple(Finding(**{**item,"severity":Severity(item["severity"])}) for item in data["findings"])
    request=AssessmentRequest(data["correlation_id"],actor,tuple(data["surfaces"]),findings,evidence,data["evaluated_at"],data.get("requested_steps",1),data.get("requested_tool_calls",0))
    result=_jsonable(assess(request))
    output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__ == "__main__": main()
