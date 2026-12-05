"""Python service ports for review. Implementations belong to downstream tasks."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol

from .schemas import (
    Approval, ContractError, ControllerInput, ExceptionCase, Outcome, Plan, Record, RunResult,
)


@dataclass(frozen=True, kw_only=True)
class ValidationIssue(Record):
    field: str
    code: str
    message: str
    row: int | None = None
    severity: Literal["error", "warning"] = "error"


@dataclass(frozen=True, kw_only=True)
class ImportReport(Record):
    batch_id: str
    input_version: str | None
    accepted_rows: int
    duplicate_rows: int
    issues: tuple[ValidationIssue, ...]


@dataclass(frozen=True, kw_only=True)
class ShiftRequest(Record):
    shift_id: str
    as_of: datetime
    available_minutes: float
    config_version: str
    input_version: str
    cases: tuple[ExceptionCase, ...]

    def _check(self):
        if any(c.assessed_at > self.as_of for c in self.cases):
            raise ContractError("cases", "future_assessment")


@dataclass(frozen=True, kw_only=True)
class OutcomeReceipt(Record):
    outcome_id: str
    released_minutes: float
    replan_required: bool


class Operations(Protocol):
    def import_records(
        self, batch_id: str, kind: Literal["events", "snapshots"], csv_data: bytes,
        *, confirm: bool,
    ) -> ImportReport: ...

    def build_cases(self, observations: ControllerInput) -> tuple[ExceptionCase, ...]: ...

    def plan_shift(self, request: ShiftRequest) -> Plan: ...

    def approve_action(self, decision: Approval) -> Approval | ValidationIssue: ...

    def record_outcome(self, outcome: Outcome) -> OutcomeReceipt | ValidationIssue: ...


class Evaluation(Protocol):
    def run_benchmark(
        self, *, scenario_version: str, policy: str, seed: int, config_version: str,
        model_version: str | None,
    ) -> RunResult: ...
