"""Verification suite for SNT-007 persistent storage and versioned state."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
import sqlite3
import threading

import pytest

from data.examples import worked_shift as fixture
from sentinel import schemas as s
from sentinel.interfaces import ImportReport, OutcomeReceipt, ValidationIssue
from sentinel.sqlite_store import SQLiteStateStore
from sentinel.storage import (
    DEFAULT_CONFIG_VERSION,
    DEFAULT_DB_PATH,
    STORAGE_SCHEMA_VERSION,
    ConflictError,
    NotFoundError,
    StaleStateError,
    StateStore,
    StorageValidationError,
    StorageVersionError,
    TransientUIDraft,
    resolve_db_path,
)

T0 = datetime(2026, 2, 1, 8, 0, tzinfo=UTC)
T1 = T0 + timedelta(minutes=15)
T2 = T0 + timedelta(minutes=30)
T_LOCAL = datetime(2026, 2, 1, 13, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))  # == T0 in UTC


def _sample_event(event_id: str = "evt-1", available_at: datetime = T0, quantity: float | None = 2.0) -> s.Event:
    return s.Event(
        event_id=event_id,
        event_type="short_pick",
        quantity=quantity,
        sku="SKU-100",
        lot="LOT-1",
        location="BIN-A1",
        unit="each",
        effective_at=T0,
        available_at=available_at,
        source="synthetic wms export",
        synthetic=True,
        device_id="scanner-1",
        transaction_id=f"tx-{event_id}",
    )


def _sample_snapshot(snapshot_id: str = "snap-1", recorded_quantity: float = -3.0, available_at: datetime = T0) -> s.StockSnapshot:
    return s.StockSnapshot(
        snapshot_id=snapshot_id,
        recorded_quantity=recorded_quantity,
        sku="SKU-100",
        lot="LOT-1",
        location="BIN-A1",
        unit="each",
        effective_at=T0,
        available_at=available_at,
        source="synthetic wms snapshot",
        synthetic=True,
    )


def _sample_case(case_id: str = "case-1", status: str = "open", critical_reason: str | None = "negative stock") -> s.ExceptionCase:
    return s.ExceptionCase(
        case_id=case_id,
        sku="SKU-100",
        lot="LOT-1",
        location="BIN-A1",
        concern="Negative recorded balance on pick bin",
        assessed_at=T0,
        review_due_at=T2,
        critical_reason=critical_reason,
        status=status,
        evidence=(
            s.Evidence(
                evidence_id=f"ev-{case_id}-1",
                observation_id="snap-1",
                available_at=T0,
                group="inventory_state",
                source_id="wms",
            ),
        ),
        missing_fields=("device_id",),
        risk=s.RiskEstimate(
            probability=None,
            model_version=None,
            feature_version="feat.v1",
            calibration="unchecked",
            unavailable_reason="no fitted model connected",
        ),
    )


def _sample_plan(
    plan_id: str = "plan-1",
    version: int = 1,
    config_version: str = "cfg-v1",
    available_minutes: float = 50.0,
    planned_minutes: float = 3.0,
) -> s.Plan:
    action = s.ActionOption(
        action_id="act-1",
        case_id="case-1",
        kind="verify",
        planned_minutes=planned_minutes,
        follow_up_minutes=5.0,
        reserved_minutes=planned_minutes + 5.0,
        expected_loss_reduction=None,
        disruption_lkr=0.0,
        estimate_source="synthetic assumptions",
        confirmed_checks=(),
        ineligible_reason=None,
    )
    return s.Plan(
        plan_id=plan_id,
        version=version,
        shift_id="shift-2026-02-01-am",
        as_of=T0,
        input_version="inp-1",
        model_version=None,
        config_version=config_version,
        available_minutes=available_minutes,
        audit_reserve_minutes=8.0,
        actions=(action,),
        tickets=(),
        unserved_mandatory_ids=(),
        shortfall_minutes=0.0,
        solver_status="optimal",
    )


def test_storage_protocol_and_db_path_resolution(monkeypatch: pytest.MonkeyPatch, tmp_path):
    monkeypatch.delenv("SENTINEL_DB_PATH", raising=False)
    assert resolve_db_path() == DEFAULT_DB_PATH
    monkeypatch.setenv("SENTINEL_DB_PATH", str(tmp_path / "env.sqlite3"))
    assert resolve_db_path() == tmp_path / "env.sqlite3"
    assert resolve_db_path(tmp_path / "explicit.sqlite3") == tmp_path / "explicit.sqlite3"

    with SQLiteStateStore(":memory:") as store:
        assert isinstance(store, StateStore)
        assert store.storage_schema_version() == STORAGE_SCHEMA_VERSION


def test_schema_version_rejection_for_newer_database(tmp_path):
    db_file = tmp_path / "future.sqlite3"
    with SQLiteStateStore(db_file) as store:
        assert store.storage_schema_version() == 1

    conn = sqlite3.connect(db_file)
    conn.execute("PRAGMA user_version = 99")
    conn.commit()
    conn.close()

    with pytest.raises(StorageVersionError):
        SQLiteStateStore(db_file)


def test_restart_preserves_all_eight_persisted_domains_and_worked_shift(tmp_path):
    db_file = tmp_path / "nested" / "sentinel.sqlite3"

    cfg_settings = {
        "labour_lkr_per_minute": 1.0,
        "audit_fraction": 0.1,
        "audit_count_minutes": 8,
        "horizon_hours": 8,
    }
    report = ImportReport(
        batch_id="batch-1",
        input_version="inp-1",
        accepted_rows=2,
        duplicate_rows=0,
        issues=(ValidationIssue(field="device_id", code="missing_optional", message="Optional", row=2, severity="warning"),),
    )
    snap_negative = _sample_snapshot(recorded_quantity=-5.0)
    evt_local_tz = replace(_sample_event("evt-tz", available_at=T_LOCAL), effective_at=T_LOCAL)
    case = _sample_case()

    # Include the SNT-005 synthetic worked-shift Plan with RepairTicket to test full schema round-trip.
    opt_selected = {"B", "C"}
    worked_actions = (
        tuple(a for a in fixture.ACTION_OPTIONS if a.action_id in fixture.MANDATORY_ACTION_IDS)
        + tuple(a for a in fixture.SHOWN_ACTIONS if a.case_id in opt_selected)
        + tuple(a for a in fixture.DEFER_ACTIONS if a.case_id not in opt_selected | {"A"})
    )
    worked_plan = s.Plan(
        plan_id="worked-plan",
        version=1,
        shift_id=fixture.SHIFT.shift_id,
        as_of=fixture.SHIFT.as_of,
        input_version=fixture.SHIFT.input_version,
        model_version=None,
        config_version="cfg-v1",
        available_minutes=fixture.SHIFT.available_minutes,
        audit_reserve_minutes=8,
        actions=worked_actions,
        tickets=fixture.REPAIR_TICKETS,
        unserved_mandatory_ids=(),
        shortfall_minutes=0,
        solver_status="feasible",
    )

    plan = _sample_plan(config_version="cfg-v1")
    approval = s.Approval(
        approval_id="app-1",
        plan_id=plan.plan_id,
        plan_version=plan.version,
        action_id="act-1",
        supervisor_id="sup-1",
        decided_at=T1,
        decision="approve",
    )
    finding = s.VerifiedFinding(
        outcome_id="out-1",
        case_id=case.case_id,
        verified_at=T2,
        source="synthetic count verification",
        finding="Verified -5 units mismatch in active pick bin",
    )
    outcome = s.Outcome(
        outcome_id="out-1",
        case_id=case.case_id,
        approval=approval,
        completed_at=T2,
        actual_minutes=5.0,
        status="resolved",
        finding=finding,
    )
    run = s.RunResult(
        run_id="run-1",
        policy="sentinel_fixture",
        scenario_version="nominal-v1",
        seed=101,
        config_version="cfg-v1",
        model_version="logreg-v1",
        synthetic=True,
        runtime_seconds=1.25,
        components=(
            s.MetricComponent(name="record_accuracy", value=92.5, unit="percent"),
            s.MetricComponent(name="unnecessary_intervention", value=12.0, unit="percent"),
        ),
        status="complete",
        failure_reason=None,
    )

    with SQLiteStateStore(db_file) as store:
        saved_cfg = store.save_configuration(
            config_version="cfg-v1",
            name="Synthetic nominal baseline",
            settings=cfg_settings,
            synthetic=True,
            estimate_source="proposal_assumptions",
            now=T0,
        )
        saved_model = store.save_model_reference(
            model_version="logreg-v1",
            feature_version="feat.v1",
            model_family="logistic_regression",
            calibration="synthetic_validation",
            synthetic=True,
            threshold=0.55,
            artifact_uri="models/logreg_v1.pkl",
            details={"dev_seeds": [1, 2, 3]},
            activate=True,
            now=T0,
        )
        saved_snap_import = store.save_import(
            report,
            kind="snapshots",
            snapshots=(snap_negative,),
            source_checksum="sha256-snap",
            now=T0,
        )
        saved_evt_import = store.save_import(
            replace(report, batch_id="batch-2", accepted_rows=1, duplicate_rows=0, issues=()),
            kind="events",
            events=(evt_local_tz,),
            now=T0,
        )
        saved_cases = store.save_cases((case,), now=T0)
        store.save_plan(worked_plan, now=T0)
        saved_plan = store.save_plan(plan, now=T0)
        saved_approval = store.save_approval(approval, reason="Critical verification required", now=T1)
        saved_outcome = store.save_outcome(outcome, now=T2)
        saved_run = store.save_experiment_run(run, now=T2)

        assert saved_cases[0].metadata.config_version == "cfg-v1"
        assert saved_cases[0].metadata.schema_version == "snt-004.draft1"
        assert saved_cases[0].metadata.storage_schema_version == 1
        assert saved_cases[0].metadata.created_at == T0
        assert saved_outcome.receipt == OutcomeReceipt(
            outcome_id="out-1",
            released_minutes=3.0,
            replan_required=True,
        )

    # Simulate full process restart with a fresh SQLiteStateStore handle on the same file.
    with SQLiteStateStore(db_file) as restarted:
        reloaded_cfg = restarted.get_active_configuration()
        assert reloaded_cfg == saved_cfg
        assert reloaded_cfg.settings == cfg_settings

        reloaded_model = restarted.get_active_model_reference()
        assert reloaded_model == saved_model

        reloaded_snap_import = restarted.get_import("batch-1")
        assert reloaded_snap_import == saved_snap_import
        assert reloaded_snap_import.snapshots[0].recorded_quantity == -5.0

        reloaded_evt_import = restarted.get_import("batch-2")
        assert reloaded_evt_import == saved_evt_import
        assert reloaded_evt_import.events[0].available_at == T0
        assert reloaded_evt_import.events[0].available_at.utcoffset() == timedelta(0)

        reloaded_case = restarted.get_case("case-1")
        assert reloaded_case == saved_cases[0]
        assert reloaded_case.case == case

        reloaded_worked = restarted.get_plan("worked-plan")
        assert reloaded_worked is not None
        assert reloaded_worked.plan == worked_plan

        reloaded_plan = restarted.get_plan("plan-1")
        assert reloaded_plan == saved_plan

        reloaded_approval = restarted.get_approval("app-1")
        assert reloaded_approval == saved_approval

        reloaded_outcome = restarted.get_outcome("out-1")
        assert reloaded_outcome == saved_outcome
        assert reloaded_outcome.outcome == outcome

        reloaded_run = restarted.get_experiment_run("run-1")
        assert reloaded_run == saved_run
        assert reloaded_run.run == run


def test_failed_writes_do_not_leave_partial_updates(tmp_path):
    db_file = tmp_path / "atomic.sqlite3"
    with SQLiteStateStore(db_file) as store:
        e1 = _sample_event("evt-1")
        e2 = _sample_event("evt-2")
        store.save_import(
            ImportReport(batch_id="batch-ok", input_version="inp-1", accepted_rows=1, duplicate_rows=0, issues=()),
            kind="events",
            events=(e1,),
        )

        # Batch fails on the second event (conflicting reuse of evt-1): neither batch-bad nor evt-2 may persist.
        conflicting_e1 = replace(e1, quantity=99.0)
        with pytest.raises(ConflictError):
            store.save_import(
                ImportReport(batch_id="batch-bad", input_version="inp-2", accepted_rows=2, duplicate_rows=0, issues=()),
                kind="events",
                events=(e2, conflicting_e1),
            )
        assert store.get_import("batch-bad") is None
        assert [e.event_id for e in store.list_events()] == ["evt-1"]

        # Multi-case batch rollback when second case fails stale expected_version check.
        c1 = _sample_case("c-1")
        c2 = _sample_case("c-2")
        store.save_cases((c1,))
        with pytest.raises(StaleStateError):
            store.save_cases(
                (replace(c1, status="planned"), c2),
                expected_versions={"c-1": 1, "c-2": 5},
            )
        assert store.get_case("c-1").case.status == "open"
        assert store.get_case("c-2") is None

        # Composite transaction rollback across cases + plan + approval.
        with pytest.raises(RuntimeError, match="simulated crash"):
            with store.transaction():
                store.save_cases((c2,))
                store.save_plan(_sample_plan("plan-tx", version=1))
                raise RuntimeError("simulated crash")
        assert store.get_case("c-2") is None
        assert store.get_plan("plan-tx") is None

        # Nested savepoint rollback preserves outer transaction work when handled explicitly.
        with store.transaction():
            store.save_cases((c2,))
            try:
                with store.transaction():
                    store.save_plan(_sample_plan("plan-inner", version=1))
                    raise RuntimeError("inner failure")
            except RuntimeError:
                pass
        assert store.get_case("c-2") is not None
        assert store.get_plan("plan-inner") is None


def test_stale_plan_writes_and_concurrent_writers_cannot_overwrite_newer_version(tmp_path):
    db_file = tmp_path / "concurrency.sqlite3"
    with SQLiteStateStore(db_file) as store:
        v1 = _sample_plan("plan-shared", version=1, available_minutes=50.0, planned_minutes=3.0)
        stored_v1 = store.save_plan(v1, expected_version=0, now=T0)
        assert stored_v1.is_current is True
        assert stored_v1.is_stale is False

        v2 = _sample_plan("plan-shared", version=2, available_minutes=45.0, planned_minutes=4.0)
        stored_v2 = store.save_plan(v2, expected_version=1, now=T1)
        assert stored_v2.is_current is True
        assert stored_v2.is_stale is False

        reloaded_v1 = store.get_plan("plan-shared", version=1)
        assert reloaded_v1 is not None
        assert reloaded_v1.is_current is False
        assert reloaded_v1.is_stale is True
        assert reloaded_v1.superseded_by_version == 2

        # Write 1 to stale plan: trying to write v1 again (even modified) cannot overwrite or downgrade v2.
        with pytest.raises(StaleStateError):
            store.save_plan(replace(v1, available_minutes=99.0))
        # Write 2 to stale plan: trying to update from expected_version=1 fails against current v2.
        with pytest.raises(StaleStateError):
            store.save_plan(replace(v2, version=3, available_minutes=99.0), expected_version=1)
        # Write 3 without expected_version trying to replace v2 with different content fails.
        with pytest.raises(StaleStateError):
            store.save_plan(replace(v2, available_minutes=99.0))

        # Stale plan v1 cannot be approved.
        with pytest.raises(StaleStateError):
            store.save_approval(
                s.Approval(
                    approval_id="app-stale",
                    plan_id="plan-shared",
                    plan_version=1,
                    action_id="act-1",
                    supervisor_id="sup-1",
                    decided_at=T2,
                    decision="approve",
                )
            )

        assert store.get_plan("plan-shared").plan == v2

    # Two independent store connections racing concurrently from stale v2 -> v3: strictly one wins.
    v3_a = _sample_plan("plan-shared", version=3, available_minutes=40.0, planned_minutes=5.0)
    v3_b = _sample_plan("plan-shared", version=3, available_minutes=30.0, planned_minutes=6.0)
    barrier = threading.Barrier(2)

    def _attempt(candidate: s.Plan) -> str:
        with SQLiteStateStore(db_file) as worker:
            barrier.wait(timeout=5)
            try:
                worker.save_plan(candidate, expected_version=2)
                return "ok"
            except StaleStateError:
                return "stale"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(_attempt, [v3_a, v3_b]))

    assert sorted(outcomes) == ["ok", "stale"]
    with SQLiteStateStore(db_file) as reader:
        latest = reader.get_plan("plan-shared")
        assert latest is not None
        assert latest.plan.version == 3
        expected_winner = v3_a if outcomes[0] == "ok" else v3_b
        assert latest.plan == expected_winner

    # Two concurrent writes both targeting stale v1/v2 after v3 is committed: both fail, v3 intact.
    stale_barrier = threading.Barrier(2)

    def _attempt_stale(candidate: s.Plan) -> str:
        with SQLiteStateStore(db_file) as worker:
            stale_barrier.wait(timeout=5)
            try:
                worker.save_plan(candidate, expected_version=1)
                return "ok"
            except StaleStateError:
                return "stale"

    with ThreadPoolExecutor(max_workers=2) as pool:
        stale_outcomes = list(
            pool.map(
                _attempt_stale,
                [
                    replace(v3_a, version=2, available_minutes=22.0),
                    replace(v3_b, version=4, available_minutes=23.0),
                ],
            )
        )
    assert stale_outcomes == ["stale", "stale"]
    with SQLiteStateStore(db_file) as reader:
        assert reader.get_plan("plan-shared").plan == expected_winner


def test_configuration_change_marks_mismatched_plans_stale_and_blocks_approval(tmp_path):
    db_file = tmp_path / "config_stale.sqlite3"
    with SQLiteStateStore(db_file) as store:
        store.save_configuration(
            config_version="cfg-1",
            name="v1",
            settings={"audit_fraction": 0.1},
            synthetic=True,
            estimate_source="assumptions",
            now=T0,
        )
        plan = _sample_plan("plan-cfg", version=1, config_version="cfg-1")
        store.save_plan(plan, now=T0)

        store.save_configuration(
            config_version="cfg-2",
            name="v2",
            settings={"audit_fraction": 0.15},
            synthetic=True,
            estimate_source="assumptions",
            now=T1,
        )

        stale_plan = store.get_plan("plan-cfg", version=1)
        assert stale_plan is not None
        assert stale_plan.is_stale is True
        assert "cfg-2" in (stale_plan.stale_reason or "")

        with pytest.raises(StaleStateError):
            store.save_approval(
                s.Approval(
                    approval_id="app-after-cfg",
                    plan_id="plan-cfg",
                    plan_version=1,
                    action_id="act-1",
                    supervisor_id="sup-1",
                    decided_at=T2,
                    decision="approve",
                )
            )


def test_operational_boundaries_idempotency_and_transient_ui_separation(tmp_path):
    db_file = tmp_path / "boundaries.sqlite3"
    with SQLiteStateStore(db_file) as store:
        # Unconfirmed preview imports and transient UI drafts cannot be saved as operational state.
        preview = ImportReport(
            batch_id="preview-only",
            input_version=None,
            accepted_rows=0,
            duplicate_rows=0,
            issues=(),
        )
        with pytest.raises(StorageValidationError):
            store.save_import(preview, kind="events", events=())

        draft = TransientUIDraft(screen="Imports", batch_draft="receiving-shift-2")
        assert draft.persisted is False

        # Identical event across two import batches preserves original batch provenance and does not duplicate.
        e1 = _sample_event("evt-1", available_at=T0)
        e_future = _sample_event("evt-future", available_at=T2)
        store.save_import(
            ImportReport(batch_id="b1", input_version="i1", accepted_rows=2, duplicate_rows=0, issues=()),
            kind="events",
            events=(e1, e_future),
            now=T0,
        )
        store.save_import(
            ImportReport(batch_id="b2", input_version="i2", accepted_rows=0, duplicate_rows=1, issues=()),
            kind="events",
            events=(e1,),
            now=T1,
        )
        assert [e.event_id for e in store.list_events()] == ["evt-1", "evt-future"]

        # Save case, plan, approval, outcome, and experiment run.
        case = _sample_case()
        store.save_cases((case,), now=T0)
        plan = _sample_plan(config_version=DEFAULT_CONFIG_VERSION)
        store.save_plan(plan, now=T0)
        approval = s.Approval(
            approval_id="app-1",
            plan_id=plan.plan_id,
            plan_version=1,
            action_id="act-1",
            supervisor_id="sup-1",
            decided_at=T1,
            decision="approve",
        )
        store.save_approval(approval, now=T1)

        # Cannot create a second conflicting approval on the same action/version.
        with pytest.raises(ConflictError):
            store.save_approval(replace(approval, approval_id="app-2", decision="reject"), now=T1)

        finding_future = s.VerifiedFinding(
            outcome_id="out-1",
            case_id="case-1",
            verified_at=T2,
            source="verified count",
            finding="Confirmed shortfall",
        )
        outcome = s.Outcome(
            outcome_id="out-1",
            case_id="case-1",
            approval=approval,
            completed_at=T2,
            actual_minutes=5.0,
            status="resolved",
            finding=finding_future,
        )
        first = store.save_outcome(outcome, now=T2)
        replay = store.save_outcome(outcome, now=T2)
        assert replay == first

        # Duplicate completion for the same approval under a different outcome_id is rejected.
        with pytest.raises(ConflictError):
            store.save_outcome(
                replace(outcome, outcome_id="out-dup", finding=replace(finding_future, outcome_id="out-dup")),
                now=T2,
            )

        # Recording an outcome without a stored approval or case is rejected.
        with pytest.raises(NotFoundError):
            store.save_outcome(
                replace(
                    outcome,
                    outcome_id="out-missing-app",
                    approval=replace(approval, approval_id="missing-app"),
                    finding=replace(finding_future, outcome_id="out-missing-app"),
                )
            )

        # Controller input at T1 excludes T2 future event and T2 future verified finding.
        ctrl_t1 = store.load_controller_input(T1)
        assert [e.event_id for e in ctrl_t1.events] == ["evt-1"]
        assert ctrl_t1.history == ()

        ctrl_t2 = store.load_controller_input(T2)
        assert [e.event_id for e in ctrl_t2.events] == ["evt-1", "evt-future"]
        assert ctrl_t2.history == (finding_future,)

        # Experiment runs stay isolated from operational resets.
        run = s.RunResult(
            run_id="bench-1",
            policy="sentinel",
            scenario_version="s1",
            seed=1,
            config_version="cfg-1",
            model_version=None,
            synthetic=True,
            runtime_seconds=0.5,
            components=(),
            status="complete",
            failure_reason=None,
        )
        store.save_experiment_run(run, now=T2)
        store.reset_operational_state()
        assert store.list_cases() == ()
        assert store.list_outcomes() == ()
        assert store.list_events() == ()
        assert store.get_experiment_run("bench-1").run == run


def test_workspace_isolation_separates_demo_sessions(tmp_path):
    db_file = tmp_path / "sessions.sqlite3"
    with SQLiteStateStore(db_file, workspace_id="reviewer-a") as store_a, SQLiteStateStore(
        db_file, workspace_id="reviewer-b"
    ) as store_b:
        store_a.save_cases((_sample_case("shared-case-id", status="open"),), now=T0)
        store_b.save_cases((_sample_case("shared-case-id", status="deferred"),), now=T0)

        assert store_a.get_case("shared-case-id").case.status == "open"
        assert store_b.get_case("shared-case-id").case.status == "deferred"

        store_a.reset_operational_state()
        assert store_a.get_case("shared-case-id") is None
        assert store_b.get_case("shared-case-id").case.status == "deferred"


def test_list_filters_superseding_rollback_and_worked_ticket_isolation(tmp_path):
    db_file = tmp_path / "filters.sqlite3"
    with SQLiteStateStore(db_file) as store:
        # Failed supersedes_plan_id rolls back the new plan atomically.
        p1 = _sample_plan("p-existing", version=1)
        store.save_plan(p1, now=T0)
        with pytest.raises(NotFoundError):
            store.save_plan(_sample_plan("p-new", version=1), supersedes_plan_id="does-not-exist", now=T1)
        assert store.get_plan("p-new") is None

        # Pre-shift RepairTicket findings embedded in a Plan do not leak into outcome-backed ControllerInput.history.
        worked_actions = (
            tuple(a for a in fixture.ACTION_OPTIONS if a.action_id in fixture.MANDATORY_ACTION_IDS)
            + tuple(a for a in fixture.SHOWN_ACTIONS if a.case_id in {"B", "C"})
            + tuple(a for a in fixture.DEFER_ACTIONS if a.case_id not in {"A", "B", "C"})
        )
        worked_plan = s.Plan(
            plan_id="worked-only",
            version=1,
            shift_id=fixture.SHIFT.shift_id,
            as_of=fixture.SHIFT.as_of,
            input_version=fixture.SHIFT.input_version,
            model_version=None,
            config_version=fixture.SHIFT.config_version,
            available_minutes=fixture.SHIFT.available_minutes,
            audit_reserve_minutes=8,
            actions=worked_actions,
            tickets=fixture.REPAIR_TICKETS,
            unserved_mandatory_ids=(),
            shortfall_minutes=0,
            solver_status="feasible",
        )
        store.save_plan(worked_plan, now=T0)
        assert store.load_controller_input(fixture.SHIFT.as_of).history == ()

        # Verify list_* filters and mark_plan_stale.
        store.save_cases((_sample_case("c-open", status="open"), _sample_case("c-def", status="deferred")), now=T0)
        assert [c.case.case_id for c in store.list_cases(status="deferred")] == ["c-def"]
        store.mark_plan_stale("p-existing", expected_version=1, reason="manual invalidation", now=T1)
        assert [p.plan.plan_id for p in store.list_plans(include_stale=False)] == ["worked-only"]
        assert [p.plan.plan_id for p in store.list_plans(shift_id="shift-2026-02-01-am")] == ["p-existing"]

        # Verify model reference activation switching and conflict rejection.
        m1 = store.save_model_reference(
            model_version="m1",
            feature_version="f1",
            model_family="logistic_regression",
            calibration="unchecked",
            synthetic=True,
            activate=True,
            now=T0,
        )
        m2 = store.save_model_reference(
            model_version="m2",
            feature_version="f1",
            model_family="logistic_regression",
            calibration="synthetic_validation",
            synthetic=True,
            threshold=0.6,
            activate=False,
            now=T0,
        )
        assert store.get_active_model_reference().model_version == m1.model_version
        store.save_model_reference(
            model_version="m2",
            feature_version="f1",
            model_family="logistic_regression",
            calibration="synthetic_validation",
            synthetic=True,
            threshold=0.6,
            activate=True,
            now=T1,
        )
        assert store.get_active_model_reference().model_version == m2.model_version
        assert [m.model_version for m in store.list_model_references()] == ["m1", "m2"]
        with pytest.raises(ConflictError):
            store.save_model_reference(
                model_version="m2",
                feature_version="f1",
                model_family="logistic_regression",
                calibration="field_validation",
                synthetic=False,
            )

        # Verify experiment run filtering and conflict checks.
        r1 = s.RunResult(
            run_id="r1", policy="sentinel", scenario_version="nominal", seed=101,
            config_version="c1", model_version=None, synthetic=True, runtime_seconds=0.2,
            components=(), status="complete", failure_reason=None,
        )
        r2 = s.RunResult(
            run_id="r2", policy="greedy", scenario_version="stress", seed=101,
            config_version="c1", model_version=None, synthetic=True, runtime_seconds=0.3,
            components=(), status="failed", failure_reason="timeout",
        )
        store.save_experiment_run(r1, now=T0)
        store.save_experiment_run(r2, now=T1)
        assert [r.run.run_id for r in store.list_experiment_runs(policy="greedy")] == ["r2"]
        assert [r.run.run_id for r in store.list_experiment_runs(scenario_version="nominal")] == ["r1"]
        with pytest.raises(ConflictError):
            store.save_experiment_run(replace(r1, seed=999))


def test_failed_outcome_shared_repair_receipt_and_inactive_config_preservation(tmp_path):
    db_file = tmp_path / "details.sqlite3"
    with SQLiteStateStore(db_file) as store:
        # Inactive configuration does not steal active status or invalidate plans.
        store.save_configuration(
            config_version="cfg-a", name="active", settings={"x": 1},
            synthetic=True, estimate_source="assumptions", activate=True, now=T0,
        )
        store.save_configuration(
            config_version="cfg-b", name="staging", settings={"x": 2},
            synthetic=True, estimate_source="assumptions", activate=False, now=T0,
        )
        assert store.get_active_configuration().config_version == "cfg-a"
        assert [c.config_version for c in store.list_configurations()] == ["cfg-a", "cfg-b"]

        # Case update preserves created_at and advances updated_at and version.
        c_open = _sample_case("case-rep", status="open")
        c_fail = _sample_case("case-fail", status="open", critical_reason=None)
        first_cases = store.save_cases((c_open, c_fail), now=T0)
        updated_cases = store.save_cases((replace(c_open, status="planned"),), now=T1)
        assert updated_cases[0].version == 2
        assert updated_cases[0].metadata.created_at == first_cases[0].metadata.created_at == T0
        assert updated_cases[0].metadata.updated_at == T1

        # Plan with a shared repair ticket and a failed ordinary action.
        ticket = s.RepairTicket(
            ticket_id="t-shared",
            finding=s.VerifiedFinding(
                outcome_id="pre-1", case_id="case-rep", verified_at=T0,
                source="synthetic pre-shift check", finding="Scanner fault",
            ),
            duration_minutes=20.0, cost_lkr=30.0, estimate_source="assumptions",
        )
        rep_action = s.ActionOption(
            action_id="a-repair", case_id="case-rep", kind="process_repair",
            planned_minutes=0.0, follow_up_minutes=0.0, reserved_minutes=0.0,
            expected_loss_reduction=70.0, disruption_lkr=0.0, estimate_source="assumptions",
            confirmed_checks=("shared_device_issue",), ineligible_reason=None, ticket_id="t-shared",
        )
        cnt_action = s.ActionOption(
            action_id="a-count", case_id="case-fail", kind="count",
            planned_minutes=8.0, follow_up_minutes=0.0, reserved_minutes=8.0,
            expected_loss_reduction=20.0, disruption_lkr=0.0, estimate_source="assumptions",
            confirmed_checks=("corroboration",), ineligible_reason=None,
        )
        plan = s.Plan(
            plan_id="plan-rep", version=1, shift_id="shift-rep", as_of=T0,
            input_version="inp-1", model_version=None, config_version="cfg-a",
            available_minutes=40.0, audit_reserve_minutes=4.0,
            actions=(rep_action, cnt_action), tickets=(ticket,),
            unserved_mandatory_ids=(), shortfall_minutes=0.0, solver_status="optimal",
        )
        store.save_plan(plan, now=T0)

        app_rep = s.Approval(
            approval_id="app-rep", plan_id="plan-rep", plan_version=1,
            action_id="a-repair", supervisor_id="sup-1", decided_at=T1, decision="approve",
        )
        app_fail = s.Approval(
            approval_id="app-fail", plan_id="plan-rep", plan_version=1,
            action_id="a-count", supervisor_id="sup-1", decided_at=T1, decision="approve",
        )
        store.save_approval(app_rep, now=T1)
        store.save_approval(app_fail, now=T1)
        assert len(store.list_approvals(plan_id="plan-rep", plan_version=1)) == 2

        out_rep = store.save_outcome(
            s.Outcome(
                outcome_id="out-rep", case_id="case-rep", approval=app_rep,
                completed_at=T2, actual_minutes=17.0, status="resolved",
                finding=s.VerifiedFinding(
                    outcome_id="out-rep", case_id="case-rep", verified_at=T2,
                    source="synthetic tech", finding="Repaired scanner cable",
                ),
            ),
            now=T2,
        )
        # Shared repair ticket had 20.0 minutes; 17.0 actual -> 3.0 minutes released.
        assert out_rep.receipt.released_minutes == 3.0
        assert out_rep.receipt.replan_required is True

        # Failed count attempt consumes 4.0 actual minutes without creating a verified finding.
        out_fail = store.save_outcome(
            s.Outcome(
                outcome_id="out-fail", case_id="case-fail", approval=app_fail,
                completed_at=T2, actual_minutes=4.0, status="failed", finding=None,
            ),
            now=T2,
        )
        assert out_fail.receipt.released_minutes == 4.0
        assert out_fail.receipt.replan_required is True
        assert [f.outcome_id for f in store.list_verified_findings()] == ["out-rep"]
        assert [o.outcome.outcome_id for o in store.list_outcomes(case_id="case-fail")] == ["out-fail"]

    # Closed store rejects further operations cleanly.
    with pytest.raises(StorageValidationError):
        store.get_case("case-rep")


