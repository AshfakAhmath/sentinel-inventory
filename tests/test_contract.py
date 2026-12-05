"""Synthetic examples for the SNT-004 Python boundary."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from sentinel import schemas as s
from sentinel.interfaces import ImportReport, OutcomeReceipt, ShiftRequest, ValidationIssue

NOW = datetime(2026, 1, 1, tzinfo=UTC)
LATER = NOW + timedelta(hours=1)
SOURCE = dict(sku="example", lot="lot", location="bin", unit="each",
              effective_at=NOW, available_at=NOW, source="synthetic fixture", synthetic=True)


def test_observed_import_and_assessment():
    event = s.Event(**SOURCE, event_id="evt", quantity=None, event_type="short_pick")
    stock = s.StockSnapshot(**SOURCE, snapshot_id="snap", recorded_quantity=-2)
    observations = s.ControllerInput(as_of=NOW, events=(event,), snapshots=(stock,), history=())
    assert observations.snapshots[0].recorded_quantity == -2
    issue = ValidationIssue(field="unit", code="unknown_unit", message="Supply unit", row=3)
    assert ImportReport(batch_id="batch", input_version=None, accepted_rows=2,
                        duplicate_rows=0, issues=(issue,)).issues == (issue,)
    evidence = s.Evidence(evidence_id="e", observation_id="snap", available_at=NOW,
                          group="inventory_state", source_id=None)
    risk = s.RiskEstimate(probability=None, model_version=None, feature_version="v1",
                         calibration="unchecked", unavailable_reason="no fitted model")
    case = s.ExceptionCase(case_id="c", sku="example", lot="lot", location="bin",
                           concern="negative balance", assessed_at=NOW, review_due_at=LATER,
                           critical_reason="negative stock", status="open", evidence=(evidence,),
                           missing_fields=("source_id",), risk=risk)
    request = ShiftRequest(shift_id="s", as_of=NOW, available_minutes=60,
                           config_version="c1", input_version="i1", cases=(case,))
    assert request.cases[0].critical_reason and risk.probability is None
    assert replace(risk, model_version="fixture", probability=0, unavailable_reason=None).probability == 0
    with pytest.raises(s.ContractError):
        replace(risk, unavailable_reason=None)
    with pytest.raises(s.ContractError):
        replace(request, as_of=NOW-timedelta(seconds=1))
    with pytest.raises(s.ContractError):
        replace(observations, events=(replace(event, available_at=LATER),))
    with pytest.raises(TypeError):
        replace(stock, physical_quantity=2)
    with pytest.raises(s.ContractError):
        replace(event, available_at=NOW.replace(tzinfo=None))


def test_shared_repair_approval_outcome_and_benchmark():
    finding = s.VerifiedFinding(outcome_id="prior", case_id="first", verified_at=NOW,
                                source="synthetic inspection", finding="device issue confirmed")
    ticket = s.RepairTicket(ticket_id="t", finding=finding, duration_minutes=20, cost_lkr=30,
                            estimate_source="fixture assumptions")
    action = s.ActionOption(action_id="a", case_id="first", kind="process_repair",
                            planned_minutes=0, follow_up_minutes=0, reserved_minutes=0,
                            expected_loss_reduction=None, disruption_lkr=0,
                            estimate_source="fixture assumptions", confirmed_checks=(),
                            ineligible_reason=None, ticket_id="t")
    plan = s.Plan(plan_id="p", version=1, shift_id="s", as_of=NOW, input_version="i1",
                  model_version=None, config_version="c1", available_minutes=25,
                  audit_reserve_minutes=3, actions=(action, replace(action, case_id="other", action_id="b")),
                  tickets=(ticket,), unserved_mandatory_ids=(), shortfall_minutes=0, solver_status="feasible")
    with pytest.raises(s.ContractError):
        replace(plan, tickets=(ticket, ticket))
    with pytest.raises(s.ContractError):
        replace(plan, available_minutes=22)
    with pytest.raises(s.ContractError):
        replace(action, kind="relocate", ticket_id=None)
    with pytest.raises(s.ContractError):
        replace(action, kind="verify", ticket_id=None, planned_minutes=5, follow_up_minutes=10)
    approval = s.Approval(approval_id="ap", plan_id="p", plan_version=1, action_id="a",
                          supervisor_id="synthetic supervisor", decided_at=NOW, decision="approve")
    outcome = s.Outcome(outcome_id="new", case_id="first", approval=approval, completed_at=LATER,
                        actual_minutes=18, status="resolved",
                        finding=replace(finding, outcome_id="new", verified_at=LATER))
    assert OutcomeReceipt(outcome_id="new", released_minutes=2, replan_required=True).released_minutes == 2
    with pytest.raises(s.ContractError):
        replace(outcome, approval=replace(approval, decision="reject"))
    with pytest.raises(s.ContractError):
        replace(outcome, finding=None)
    with pytest.raises(s.ContractError):
        s.ControllerInput(as_of=NOW, events=(), snapshots=(), history=(outcome.finding,))
    run = s.RunResult(run_id="r", policy="fixture", scenario_version="s1", config_version="c1",
                      model_version=None, seed=1, synthetic=True, runtime_seconds=0,
                      components=(), status="incomplete", failure_reason="synthetic example")
    with pytest.raises(s.ContractError):
        s.ControllerInput(as_of=LATER, events=(run,), snapshots=(), history=())
