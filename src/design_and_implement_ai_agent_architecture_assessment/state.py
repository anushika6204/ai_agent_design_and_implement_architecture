from enum import Enum
class RunState(str, Enum):
    CREATED = "created"
    VALIDATED = "validated"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"

_ALLOWED = {RunState.CREATED: {RunState.VALIDATED, RunState.FAILED}, RunState.VALIDATED: {RunState.COMPLETED, RunState.BLOCKED, RunState.FAILED}, RunState.COMPLETED: set(), RunState.BLOCKED: set(), RunState.FAILED: set()}
class StateMachine:
    def __init__(self): self.state = RunState.CREATED
    def transition(self, target: RunState) -> None:
        if target not in _ALLOWED[self.state]:
            raise ValueError(f"invalid state transition: {self.state.value} -> {target.value}")
        self.state = target
