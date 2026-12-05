"""SNT-005 synthetic arithmetic inputs from PROJECT_GUIDE.md section 8.

Every observation, prerequisite, duration, probability and benefit here is an
illustrative assumption. This is neither a planner nor an experimental result.
Codex assisted with this fixture, its documentation and independent checks.
"""

from datetime import UTC, datetime, timedelta
from fractions import Fraction

from sentinel.interfaces import ShiftRequest
from sentinel.schemas import (
    ActionOption,
    Evidence,
    ExceptionCase,
    RepairTicket,
    RiskEstimate,
    VerifiedFinding,
)

FIXTURE_VERSION = "worked-shift.assumptions.v1"
SYNTHETIC = True
AS_OF = datetime(2026, 1, 1, 8, tzinfo=UTC)
REVIEW_DUE = AS_OF + timedelta(minutes=50)
LOSS_HORIZON_HOURS = 8
LABOUR_LKR_PER_MINUTE = 1
AUDIT_FRACTION = Fraction(1, 10)
AUDIT_COUNT_MINUTES = 8

# These are proposal assumptions, not fitted RiskEstimate probabilities. In
# particular C describes a device/process fault, not an inventory-record error.
ASSUMED_PROBABILITIES = {
    "B": {"event": "record_error", "probability": 0.80},
    "C": {"event": "device_process_fault", "probability": 0.70},
    "D": {"event": "record_error", "probability": 0.60},
    "E": {"event": "record_error", "probability": 0.20},
}


def _evidence(case_id, group, source):
    return Evidence(
        evidence_id=f"synthetic-{case_id}-{group}",
        observation_id=f"synthetic-observation-{case_id}-{group}",
        available_at=AS_OF - timedelta(minutes=1),
        group=group,
        source_id=source,
    )


def _case(case_id, concern, evidence, critical_reason=None):
    return ExceptionCase(
        case_id=case_id,
        sku=f"synthetic-sku-{case_id}",
        lot=f"synthetic-lot-{case_id}",
        location=f"synthetic-bin-{case_id}",
        concern=concern,
        assessed_at=AS_OF,
        review_due_at=REVIEW_DUE,
        critical_reason=critical_reason,
        status="open",
        evidence=evidence,
        missing_fields=(),
        risk=RiskEstimate(
            probability=None,
            model_version=None,
            feature_version=FIXTURE_VERSION,
            calibration="unchecked",
            unavailable_reason="No fitted model; proposal probabilities are assumptions only",
        ),
    )


CASES = (
    _case("A", "Expired lot in active pick bin",
          (_evidence("A", "inventory_state", "synthetic-expiry-check"),),
          critical_reason="Expired goods in active pick bin; mandatory Verify"),
    _case("B", "Confirmed high-value location mismatch",
          (_evidence("B", "location", "synthetic-location-check"),)),
    _case("C", "Five failed reads from one scanner; shared device issue confirmed",
          (_evidence("C", "device_process", "synthetic-scanner-1"),)),
    _case("D", "Corroborated quantity concern; Count eligibility assumed",
          (_evidence("D", "location", "synthetic-location-report"),
           _evidence("D", "inventory_state", "synthetic-inventory-report"))),
    _case("E", "Weak slow-mover alert",
          (_evidence("E", "inventory_state", "synthetic-slow-mover-report"),)),
)

SHIFT = ShiftRequest(
    shift_id="synthetic-worked-shift",
    as_of=AS_OF,
    available_minutes=50,
    config_version=FIXTURE_VERSION,
    input_version=FIXTURE_VERSION,
    cases=CASES,
)

# A synthetic finding available before the shift supports ticket eligibility.
# It is not an outcome of the planned repair and does not update memory.
REPAIR_TICKETS = (
    RepairTicket(
        ticket_id="synthetic-scanner-repair-1",
        finding=VerifiedFinding(
            outcome_id="synthetic-prior-device-inspection",
            case_id="C",
            verified_at=AS_OF - timedelta(minutes=1),
            source="Assumed synthetic pre-shift device inspection",
            finding="Shared scanner issue confirmed; repair effect remains assumed",
        ),
        duration_minutes=20,
        cost_lkr=0,
        estimate_source=FIXTURE_VERSION,
    ),
)

# Benefits are already expected LKR over eight hours. Do not multiply them by
# ASSUMED_PROBABILITIES again. All durations include travel. No follow-up branch
# or information benefit is credited to A. Repair work is on the ticket only.
SHOWN_ACTIONS = (
    ActionOption(
        action_id="A-verify", case_id="A", kind="verify",
        planned_minutes=3, follow_up_minutes=0, reserved_minutes=3,
        expected_loss_reduction=None, disruption_lkr=0,
        estimate_source=FIXTURE_VERSION, confirmed_checks=(), ineligible_reason=None,
    ),
    ActionOption(
        action_id="B-relocate", case_id="B", kind="relocate",
        planned_minutes=12, follow_up_minutes=0, reserved_minutes=12,
        expected_loss_reduction=80, disruption_lkr=0,
        estimate_source=FIXTURE_VERSION,
        confirmed_checks=("source", "destination", "quantity", "handling", "skill", "zone"),
        ineligible_reason=None,
    ),
    ActionOption(
        action_id="C-process-repair", case_id="C", kind="process_repair",
        planned_minutes=0, follow_up_minutes=0, reserved_minutes=0,
        expected_loss_reduction=70, disruption_lkr=0,
        estimate_source=FIXTURE_VERSION, confirmed_checks=("shared_device_issue", "skill", "zone"),
        ineligible_reason=None, ticket_id=REPAIR_TICKETS[0].ticket_id,
    ),
    ActionOption(
        action_id="D-count", case_id="D", kind="count",
        planned_minutes=8, follow_up_minutes=0, reserved_minutes=8,
        expected_loss_reduction=36, disruption_lkr=0,
        estimate_source=FIXTURE_VERSION,
        confirmed_checks=("corroboration", "assumed_count_eligibility", "skill", "zone"),
        ineligible_reason=None,
    ),
)

DEFER_REASONS = {
    "A": "Mandatory critical expiry verification cannot be displaced by ordinary work",
    "B": "Confirmed relocation competes for limited discretionary capacity",
    "C": "Shared repair competes for limited discretionary capacity",
    "D": "Count competes for limited discretionary capacity",
    "E": "Weak slow-mover evidence; no additional intervention is valued in this reduced fixture",
}
DEFER_ACTIONS = tuple(
    ActionOption(
        action_id=f"{case_id}-defer", case_id=case_id, kind="defer",
        planned_minutes=0, follow_up_minutes=0, reserved_minutes=0,
        expected_loss_reduction=0, disruption_lkr=0,
        estimate_source=FIXTURE_VERSION, confirmed_checks=(),
        ineligible_reason=DEFER_REASONS[case_id] if case_id == "A" else None,
        defer_reason=reason, review_due_at=REVIEW_DUE,
    )
    for case_id, reason in DEFER_REASONS.items()
)
ACTION_OPTIONS = SHOWN_ACTIONS + DEFER_ACTIONS
MANDATORY_ACTION_IDS = ("A-verify",)
