from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

class ContractViolation(ValueError):
    """Input or state violates the assessment contract."""

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class AssessmentStatus(str, Enum):
    COMPLETED = "completed"
    BLOCKED = "blocked"
    UNRESOLVED = "unresolved"
    FAILED = "failed"

@dataclass(frozen=True)
class Actor:
    actor_id: str
    role: str
    scopes: frozenset[str]

@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source_kind: str
    source_ref: str
    observed_at: int
    correlation_id: str
    redacted: bool = True

@dataclass(frozen=True)
class Finding:
    finding_id: str
    severity: Severity
    title: str
    evidence_id: str
    impact: str
    owner: str
    recommendation: str
    verification_test: str

@dataclass(frozen=True)
class AssessmentRequest:
    correlation_id: str
    actor: Actor
    surfaces: tuple[str, ...]
    findings: tuple[Finding, ...]
    evidence: tuple[Evidence, ...]
    evaluated_at: int
    requested_steps: int = 1
    requested_tool_calls: int = 0

@dataclass(frozen=True)
class AssessmentResult:
    correlation_id: str
    status: AssessmentStatus
    readiness_score: int
    release_blocked: bool
    finding_count: int
    invalid_findings: int
    assessed_surfaces: tuple[str, ...]
    metrics: dict[str, Any] = field(default_factory=dict)
    next_action: str = ""

REQUIRED_SURFACES = frozenset({"brain", "memory", "planning", "tools", "actions", "reasoning", "communication", "deployment", "monitoring"})
WEIGHTS = {Severity.CRITICAL: 0, Severity.HIGH: 25, Severity.MEDIUM: 60, Severity.LOW: 85}
