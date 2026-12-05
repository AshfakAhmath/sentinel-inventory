"""Proposed SNT-004 immutable Python application contract."""

from dataclasses import dataclass, fields
from datetime import datetime
from functools import cache
from math import isfinite
from types import UnionType
from typing import Literal, get_args, get_origin, get_type_hints


class ContractError(ValueError):
    def __init__(self, field: str, code: str):
        self.field = field
        self.code = code
        super().__init__(f"{field}: {code}")


@cache
def _types(cls):
    return get_type_hints(cls)


def _matches(value, annotation):
    origin = get_origin(annotation)
    args = get_args(annotation)
    if origin is UnionType:
        return any(_matches(value, member) for member in args)
    if origin is Literal:
        return value in args and any(type(value) is type(item) for item in args)
    if origin is tuple:
        return type(value) is tuple and all(_matches(v, args[0]) for v in value)
    if annotation is float:
        return type(value) in (float, int) and isfinite(value)
    if annotation is str:
        return type(value) is str and bool(value.strip())
    if annotation is datetime:
        return type(value) is datetime and value.utcoffset() is not None
    return type(value) is annotation


@dataclass(frozen=True, kw_only=True)
class Record:
    schema_version: Literal["snt-004.draft1"] = "snt-004.draft1"

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if not _matches(value, _types(type(self))[field.name]):
                raise ContractError(field.name, "invalid_value")
            if field.name.endswith(("_minutes", "_lkr", "_seconds")) and value < 0:
                raise ContractError(field.name, "negative_amount")
        self._check()

    def _check(self):
        pass


@dataclass(frozen=True, kw_only=True)
class Observation(Record):
    sku: str
    lot: str
    location: str
    unit: str
    effective_at: datetime
    available_at: datetime
    source: str
    synthetic: bool
    device_id: str | None = None
    transaction_id: str | None = None

    def _check(self):
        if self.effective_at > self.available_at:
            raise ContractError("available_at", "before_observation")


@dataclass(frozen=True, kw_only=True)
class Event(Observation):
    event_id: str
    event_type: str
    quantity: float | None


@dataclass(frozen=True, kw_only=True)
class StockSnapshot(Observation):
    snapshot_id: str
    recorded_quantity: float


@dataclass(frozen=True, kw_only=True)
class Evidence(Record):
    evidence_id: str
    observation_id: str
    available_at: datetime
    group: Literal["device_process", "location", "inventory_state", "unknown"]
    source_id: str | None


@dataclass(frozen=True, kw_only=True)
class RiskEstimate(Record):
    probability: float | None
    model_version: str | None
    feature_version: str
    calibration: Literal["unchecked", "synthetic_validation", "field_validation"]
    unavailable_reason: str | None = None

    def _check(self):
        if (self.probability is None) != (self.unavailable_reason is not None):
            raise ContractError("unavailable_reason", "inconsistent_availability")
        if self.probability is not None and (
            not 0 <= self.probability <= 1 or self.model_version is None
        ):
            raise ContractError("probability", "invalid_estimate")


@dataclass(frozen=True, kw_only=True)
class ExceptionCase(Record):
    case_id: str
    sku: str
    lot: str
    location: str
    concern: str
    assessed_at: datetime
    review_due_at: datetime
    critical_reason: str | None
    status: Literal["open", "planned", "approved", "in_progress", "deferred",
                    "rejected", "failed", "resolved", "reopened"]
    evidence: tuple[Evidence, ...]
    missing_fields: tuple[str, ...]
    risk: RiskEstimate

    def _check(self):
        if any(e.available_at > self.assessed_at for e in self.evidence):
            raise ContractError("evidence", "future_observation")


@dataclass(frozen=True, kw_only=True)
class VerifiedFinding(Record):
    outcome_id: str
    case_id: str
    verified_at: datetime
    source: str
    finding: str


@dataclass(frozen=True, kw_only=True)
class ControllerInput(Record):
    as_of: datetime
    events: tuple[Event, ...]
    snapshots: tuple[StockSnapshot, ...]
    history: tuple[VerifiedFinding, ...]

    def _check(self):
        if any(o.available_at > self.as_of for o in (*self.events, *self.snapshots)):
            raise ContractError("as_of", "future_observation")
        if any(f.verified_at > self.as_of for f in self.history):
            raise ContractError("history", "future_finding")


@dataclass(frozen=True, kw_only=True)
class ActionOption(Record):
    action_id: str
    case_id: str
    kind: Literal["verify", "count", "relocate", "defer", "process_repair"]
    planned_minutes: float
    follow_up_minutes: float
    reserved_minutes: float
    expected_loss_reduction: float | None
    disruption_lkr: float
    estimate_source: str
    confirmed_checks: tuple[str, ...]
    ineligible_reason: str | None
    ticket_id: str | None = None
    defer_reason: str | None = None
    review_due_at: datetime | None = None

    def _check(self):
        if self.reserved_minutes < self.planned_minutes + self.follow_up_minutes:
            raise ContractError("reserved_minutes", "insufficient_reservation")
        if self.kind != "verify" and self.follow_up_minutes:
            raise ContractError("follow_up_minutes", "unexpected_follow_up")
        if self.kind == "defer" and not (self.defer_reason and self.review_due_at):
            raise ContractError("defer_reason", "missing_review")
        if self.kind == "process_repair":
            if not self.ticket_id or self.reserved_minutes or self.disruption_lkr:
                raise ContractError("ticket_id", "use_shared_charge")
        elif self.ticket_id:
            raise ContractError("ticket_id", "unexpected_ticket")
        if self.kind == "relocate" and self.ineligible_reason is None:
            required = {"source", "destination", "quantity", "handling"}
            if not required.issubset(self.confirmed_checks):
                raise ContractError("confirmed_checks", "missing_prerequisite")


@dataclass(frozen=True, kw_only=True)
class RepairTicket(Record):
    ticket_id: str
    finding: VerifiedFinding
    duration_minutes: float
    cost_lkr: float
    estimate_source: str


@dataclass(frozen=True, kw_only=True)
class Plan(Record):
    plan_id: str
    version: int
    shift_id: str
    as_of: datetime
    input_version: str
    model_version: str | None
    config_version: str
    available_minutes: float
    audit_reserve_minutes: float
    actions: tuple[ActionOption, ...]
    tickets: tuple[RepairTicket, ...]
    unserved_mandatory_ids: tuple[str, ...]
    shortfall_minutes: float
    solver_status: Literal["optimal", "feasible", "fallback", "failed"]

    def _check(self):
        tickets = {t.ticket_id for t in self.tickets}
        if len(tickets) != len(self.tickets) or tickets != {
            a.ticket_id for a in self.actions if a.ticket_id
        }:
            raise ContractError("tickets", "duplicate_or_unmatched_ticket")
        if any(t.finding.verified_at > self.as_of for t in self.tickets):
            raise ContractError("tickets", "future_finding")
        if self.version < 1 or any(a.ineligible_reason for a in self.actions):
            raise ContractError("actions", "invalid_selection")
        for ids in ([a.case_id for a in self.actions], [a.action_id for a in self.actions]):
            if len(ids) != len(set(ids)):
                raise ContractError("actions", "duplicate_selection")
        reserved = sum(a.reserved_minutes for a in self.actions)
        reserved += sum(t.duration_minutes for t in self.tickets)
        if reserved + self.audit_reserve_minutes > self.available_minutes:
            raise ContractError("available_minutes", "over_capacity")


@dataclass(frozen=True, kw_only=True)
class Approval(Record):
    approval_id: str
    plan_id: str
    plan_version: int
    action_id: str
    supervisor_id: str
    decided_at: datetime
    decision: Literal["approve", "reject"]


@dataclass(frozen=True, kw_only=True)
class Outcome(Record):
    outcome_id: str
    case_id: str
    approval: Approval
    completed_at: datetime
    actual_minutes: float
    status: Literal["resolved", "unresolved", "failed"]
    finding: VerifiedFinding | None

    def _check(self):
        if self.approval.decision != "approve" or self.completed_at < self.approval.decided_at:
            raise ContractError("approval", "invalid_execution")
        if self.finding and (
            self.finding.outcome_id != self.outcome_id or self.finding.case_id != self.case_id
            or self.finding.verified_at < self.completed_at
        ):
            raise ContractError("finding", "inconsistent_finding")
        if self.status == "resolved" and self.finding is None:
            raise ContractError("finding", "verification_required")


@dataclass(frozen=True, kw_only=True)
class MetricComponent(Record):
    name: str
    value: float
    unit: str


@dataclass(frozen=True, kw_only=True)
class RunResult(Record):
    run_id: str
    policy: str
    scenario_version: str
    seed: int
    config_version: str
    model_version: str | None
    synthetic: Literal[True]
    runtime_seconds: float
    components: tuple[MetricComponent, ...]
    status: Literal["complete", "incomplete", "failed"]
    failure_reason: str | None

    def _check(self):
        if (self.status == "complete") != (self.failure_reason is None):
            raise ContractError("failure_reason", "inconsistent_status")
