# Conceptual architecture review

## Scope and trust boundary
The assessment inventories nine surfaces: brain, memory, planning, tools, actions, reasoning, communication, deployment, and monitoring. `core.assess` is the named trust boundary. It calls authorization and request validation before computing a score. No live model, external tool, production data, or consequential action is invoked.

## Invariants
1. A critical finding always blocks release; a score cannot override it.
2. Every finding has independent, current, redacted evidence plus impact, owner, recommendation, and verification test.
3. Generated content is never accepted as its own independent evidence.
4. A run must pass validation before entering a terminal state.

## Failure modes
Unauthorized actor; malformed or incomplete finding; unknown architecture surface; stale/future evidence; duplicate evidence or finding ID; correlation mismatch; unredacted evidence; over-budget steps/tool calls; critical blocker; illegal state transition.

## Proposal versus verified result
A recommendation or generated statement is a proposal. A verified result must reference an independent test, trace, or review record with a correlation ID and timestamp. The implementation rejects `source_kind=generated`.

## Tempting but unsafe design and improvement
Unsafe: average all finding scores so strong areas offset a critical weakness. This hides a release blocker. Improvement: use the minimum severity weight and a separate hard block for any critical finding. Regression coverage is in `tests/test_primary.py`. A second improvement rejects self-confirming generated evidence.

## Trade-offs, assumptions, and residual risk
Deterministic rules make outcomes reproducible and testable but do not prove that evidence is truthful or that a human reviewer interpreted it correctly. The fixture is synthetic. Limits are local policy defaults; production deployments would need reviewed budgets, durable audit storage, stronger identity integration, and operational monitoring. No production secrets or personal data are used.

## Recovery ownership
A critical finding stops release and routes remediation to the finding owner. Invalid or stale evidence must be replaced by the evidence owner and the assessment rerun.
