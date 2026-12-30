# Test matrix

| Area | Test coverage | Expected result |
|---|---|---|
| Contract | required fields, missing evidence, unknown surface | reject invalid input |
| Primary | normal, no findings, critical finding | complete or block release |
| Authorization | role and scope | deny before assessment |
| Validation | duplicate, stale, future, mismatched, unredacted evidence | reject |
| Limits | steps and tool calls | reject over budget |
| State | illegal transitions and terminal state | reject transition |
| Privacy | secret redaction | secret values absent |
| Recovery | blocked and completed outcomes | explicit next action |
| Improvement | generated evidence self-confirmation | reject generated evidence |
