# Design and Implement AI Agent Architecture Assessment

A deterministic, evidence-based assessment for a multi-agent architecture. It inventories the nine required surfaces, validates provenance and policy controls, calculates a readiness score, and prevents a critical finding from being hidden by that score. It uses synthetic fixtures only; live credentials are not required.

## Requirements
- Python 3.11+
- Git (optional, for version control)

## Setup (Windows PowerShell)
```powershell
py -3.13 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[test]"
```
If you prefer the requirements file: `pip install -r requirements.txt`.

## Run the assessment
From the project root:
```powershell
python -m design_and_implement_ai_agent_architecture_assessment.cli --input examples/assessment.json --output reports/latest-assessment.json
```
If the editable install is active, the command `agent-architecture-assess` is also available. Expected fixture outcome: `completed`, readiness score `60`, one finding, and a correlation ID.

## Run tests
```powershell
pytest -q
```

## Minimal web interface
The web interface is a thin wrapper around the existing `assess()` function. It does not replace or modify the assessment policy, contract, validation, scoring, or recovery logic.

Run locally:
```powershell
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m flask --app design_and_implement_ai_agent_architecture_assessment.web run --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000`. The sample assessment JSON is preloaded. Submit it to view the result. `/healthz` is the deployment health endpoint. The `POST /assess` endpoint also accepts JSON.

## Render deployment
- Runtime: Python
- Build command: `pip install -r requirements.txt && pip install .`
- Start command: `gunicorn design_and_implement_ai_agent_architecture_assessment.web:app`
- Health check path: `/healthz`
- Python runtime: 3.13

## Architecture and contract
- `contract.py`: typed inputs, findings, evidence, statuses, and result.
- `policy.py`: role/scope authorization, schema/provenance checks, and execution limits.
- `core.py`: trust boundary and deterministic scoring mechanism.
- `state.py`: guarded state transitions.
- `evidence.py`: secret redaction helper and evidence summary.
- `recovery.py`: explicit safest next action for each terminal outcome.
- `web.py`: minimal browser interface that calls the existing assessment engine.

The nine required surfaces are brain, memory, planning, tools, actions, reasoning, communication, deployment, and monitoring. Findings require evidence ID, impact, owner, recommendation, and verification test. Evidence must be independent, current, redacted, and tied to the same correlation ID. A critical finding sets `release_blocked=true`, status `blocked`, and score `0`.

## Evidence locations
- `traces/`: redacted normal and critical-blocker traces.
- `evidence/test-matrix.md`: test-to-control mapping.
- `evidence/defect-record.md`: reproducible self-confirmation defect and regression.
- `docs/architecture-review.md`: invariants, failure modes, trade-offs, limitations, and walkthrough.
- `reports/`: generated assessment output.

## Walkthrough
1. Open `examples/assessment.json` to inspect the synthetic actor, surfaces, finding, and independent evidence.
2. Follow the call from `cli.py` to `core.assess`; authorization and validation run before scoring.
3. Inspect `tests/test_primary.py` for the critical-blocker invariant and `tests/test_boundary.py` for rejection behavior.
4. Compare `traces/normal-run.json` and `traces/critical-blocker.json`; both retain correlation IDs and explicit outcomes.

## Safety and limitations
This is an assessment harness, not a production agent runtime. It does not execute tools, actions, or model calls. It caps steps and tool calls and rejects stale, duplicate, unredacted, mismatched, or generated-as-proof evidence. The included secret redactor is a small deterministic helper, not a substitute for a managed secrets system. The default evidence-age and budget values must be reviewed before real use. Passing tests demonstrate implementation behavior, not the truth or completeness of submitted evidence.

## Recovery
- `blocked`: stop release, assign critical findings, verify remediation, and rerun.
- `completed`: review the prioritized hardening backlog before release.
- rejected input: correct authorization or provide valid independent evidence, then rerun.
