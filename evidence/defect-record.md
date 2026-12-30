# Reproducible defect record

**ID:** DEF-SELF-CONFIRM-01  
**Defect:** A generated assessment statement is supplied as the sole evidence for a finding.  
**Reproduction:** Run `pytest tests/test_privacy_and_improvement.py::test_regression_generated_evidence_cannot_self_confirm`.  
**Unsafe behavior before fix:** The assessment could treat its own generated output as independent proof.  
**Fix:** `validate_request` rejects evidence whose `source_kind` is `generated`.  
**Regression:** The test now expects `ContractViolation`; independent test/trace evidence remains accepted.
