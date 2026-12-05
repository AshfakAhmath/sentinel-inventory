"""Independent arithmetic checks, not planner or experimental performance tests."""

import json
from itertools import product
from math import ceil
from pathlib import Path

from data.examples import worked_shift as fixture
from sentinel.schemas import Plan

EXPECTED = json.loads(
    (Path(__file__).resolve().parents[1] / "data/examples/worked_shift_expected.json")
    .read_text(encoding="utf-8")
)


def _audit_minutes():
    return (ceil(fixture.SHIFT.available_minutes * fixture.AUDIT_FRACTION
                 / fixture.AUDIT_COUNT_MINUTES) * fixture.AUDIT_COUNT_MINUTES)


def _measure(actions):
    """Sum assumed inputs without importing any planner/utility implementation."""
    ticket_ids = {a.ticket_id for a in actions if a.ticket_id}
    tickets = [t for t in fixture.REPAIR_TICKETS if t.ticket_id in ticket_ids]
    assert ticket_ids == {t.ticket_id for t in tickets}
    minutes = sum(a.reserved_minutes for a in actions) + sum(t.duration_minutes for t in tickets)
    utility = sum(
        a.expected_loss_reduction - fixture.LABOUR_LKR_PER_MINUTE * a.planned_minutes
        - a.disruption_lkr for a in actions
    )
    utility -= sum(fixture.LABOUR_LKR_PER_MINUTE * t.duration_minutes + t.cost_lkr for t in tickets)
    return minutes, utility


def _mandatory():
    return tuple(a for a in fixture.ACTION_OPTIONS if a.action_id in fixture.MANDATORY_ACTION_IDS)


def _enumerate():
    options = [
        [a for a in fixture.ACTION_OPTIONS if a.case_id == c.case_id and a.ineligible_reason is None]
        for c in fixture.CASES
    ]
    fixed_minutes = sum(a.reserved_minutes for a in _mandatory()) + _audit_minutes()
    rows = {}
    for actions in product(*options):
        discretionary = [a for a in actions if a.action_id not in fixture.MANDATORY_ACTION_IDS]
        selected = tuple(a.case_id for a in discretionary if a.kind != "defer")
        minutes, utility = _measure(discretionary)
        rows[selected] = {
            "selected_cases": list(selected), "utility_lkr": utility,
            "discretionary_minutes": minutes, "total_reserved_minutes": fixed_minutes + minutes,
            "feasible": fixed_minutes + minutes <= fixture.SHIFT.available_minutes,
        }
    return rows


def test_fixture_identity_and_reduced_action_space():
    assert fixture.SYNTHETIC is True
    assert EXPECTED["classification"] == "synthetic_arithmetic_expectations"
    assert EXPECTED["experimental_performance_result"] is False
    assert EXPECTED["fixture_version"] == fixture.FIXTURE_VERSION
    assert fixture.LOSS_HORIZON_HOURS == 8
    assert [c.case_id for c in fixture.CASES] == list("ABCDE")
    assert fixture.ASSUMED_PROBABILITIES == {
        "B": {"event": "record_error", "probability": 0.8},
        "C": {"event": "device_process_fault", "probability": 0.7},
        "D": {"event": "record_error", "probability": 0.6},
        "E": {"event": "record_error", "probability": 0.2},
    }
    assert all(c.risk.probability is None and c.risk.model_version is None for c in fixture.CASES)
    assert all(a.estimate_source == fixture.FIXTURE_VERSION for a in fixture.ACTION_OPTIONS)
    for case in fixture.CASES:
        eligible = [a.kind for a in fixture.ACTION_OPTIONS
                    if a.case_id == case.case_id and a.ineligible_reason is None]
        assert eligible == EXPECTED["eligible_action_kinds"][case.case_id]
    assert fixture.CASES[0].critical_reason
    assert next(a for a in fixture.DEFER_ACTIONS if a.case_id == "A").ineligible_reason
    assert all(a.defer_reason and a.review_due_at == fixture.REVIEW_DUE for a in fixture.DEFER_ACTIONS)
    assert len(fixture.CASES[2].evidence) == 1  # Five reads share one source group.
    assert {e.group for e in fixture.CASES[3].evidence} == {"location", "inventory_state"}


def test_mandatory_and_whole_action_audit_reserves():
    mandatory = _mandatory()
    assert [{"case_id": a.case_id, "action_id": a.action_id,
             "reserved_minutes": a.reserved_minutes, "utility_lkr": a.expected_loss_reduction}
            for a in mandatory] == EXPECTED["mandatory_work"]
    assert mandatory[0].follow_up_minutes == 0
    assert str(fixture.AUDIT_FRACTION) == EXPECTED["audit_reserve"]["fraction"]
    assert fixture.AUDIT_COUNT_MINUTES == EXPECTED["audit_reserve"]["whole_count_minutes"]
    assert _audit_minutes() / fixture.AUDIT_COUNT_MINUTES == EXPECTED["audit_reserve"]["count"]
    assert _audit_minutes() == EXPECTED["audit_reserve"]["reserved_minutes"]
    assert fixture.SHIFT.available_minutes == EXPECTED["available_minutes"]
    assert (fixture.SHIFT.available_minutes - _audit_minutes()
            - sum(a.reserved_minutes for a in mandatory)) == EXPECTED["discretionary_minutes"]


def test_net_utilities_and_single_shared_repair_charge():
    for action in fixture.SHOWN_ACTIONS:
        expected = EXPECTED["standalone_net_utility_lkr"][action.case_id]
        if expected is None:
            assert action.expected_loss_reduction is None
        else:
            assert _measure([action])[1] == expected
    assert _measure([fixture.DEFER_ACTIONS[-1]]) == (0, EXPECTED["standalone_net_utility_lkr"]["E"])
    repair = next(a for a in fixture.SHOWN_ACTIONS if a.kind == "process_repair")
    assert repair.planned_minutes == repair.reserved_minutes == repair.disruption_lkr == 0
    assert len(fixture.REPAIR_TICKETS) == 1
    assert repair.ticket_id == fixture.REPAIR_TICKETS[0].ticket_id
    assert fixture.REPAIR_TICKETS[0].finding.verified_at <= fixture.SHIFT.as_of


def test_every_permitted_combination_and_unique_optimum():
    rows = _enumerate()
    assert rows == {tuple(row["selected_cases"]): row for row in EXPECTED["combinations"]}
    feasible = [row for row in rows.values() if row["feasible"]]
    best = max(row["utility_lkr"] for row in feasible)
    winners = [row for row in feasible if row["utility_lkr"] == best]
    expected = EXPECTED["optimum"]
    assert len(winners) == 1
    expected_row = {key: value for key, value in expected.items() if key != "unused_minutes"}
    assert winners[0] == expected_row | {"feasible": True}
    assert fixture.SHIFT.available_minutes - winners[0]["total_reserved_minutes"] == expected["unused_minutes"]
    assert rows[("B", "C", "D")]["discretionary_minutes"] > EXPECTED["discretionary_minutes"]


def test_greedy_utility_per_minute_skips_actions_that_do_not_fit():
    candidates = [a for a in fixture.SHOWN_ACTIONS if a.action_id not in fixture.MANDATORY_ACTION_IDS]
    ranked = sorted(candidates, key=lambda a: _measure([a])[1] / _measure([a])[0], reverse=True)
    assert [a.case_id for a in ranked] == EXPECTED["greedy"]["ranking"]
    remaining = fixture.SHIFT.available_minutes - _audit_minutes() - sum(a.reserved_minutes for a in _mandatory())
    selected = []
    for action in ranked:
        minutes, _ = _measure([action])
        if minutes <= remaining:
            selected.append(action)
            remaining -= minutes
    minutes, utility = _measure(selected)
    assert {
        "ranking": [a.case_id for a in ranked],
        "selected_cases": [a.case_id for a in selected],
        "utility_lkr": utility, "discretionary_minutes": minutes,
        "total_reserved_minutes": fixture.SHIFT.available_minutes - remaining,
    } == EXPECTED["greedy"]


def test_expected_selection_validates_against_shared_plan_record():
    """Construct an illustrative feasible record, without calling a planner."""
    selected_ids = set(EXPECTED["optimum"]["selected_cases"])
    actions = _mandatory() + tuple(a for a in fixture.SHOWN_ACTIONS if a.case_id in selected_ids)
    actions += tuple(a for a in fixture.DEFER_ACTIONS if a.case_id not in selected_ids | {"A"})
    plan = Plan(
        plan_id="synthetic-arithmetic-record", version=1,
        shift_id=fixture.SHIFT.shift_id, as_of=fixture.SHIFT.as_of,
        input_version=fixture.SHIFT.input_version, model_version=None,
        config_version=fixture.SHIFT.config_version, available_minutes=fixture.SHIFT.available_minutes,
        audit_reserve_minutes=_audit_minutes(), actions=actions, tickets=fixture.REPAIR_TICKETS,
        unserved_mandatory_ids=(), shortfall_minutes=0, solver_status="feasible",
    )
    assert len(plan.actions) == len(fixture.CASES)
    assert (sum(a.reserved_minutes for a in plan.actions)
            + sum(t.duration_minutes for t in plan.tickets)
            + plan.audit_reserve_minutes) == EXPECTED["optimum"]["total_reserved_minutes"]
