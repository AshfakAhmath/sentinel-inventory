"""SQLite implementation of the replaceable SNT-007 `StateStore` interface.

Uses explicit `BEGIN IMMEDIATE` / `SAVEPOINT` transactions, `PRAGMA foreign_keys = ON`,
schema migration versioning, UTC timestamps, idempotent replays, conflict checks,
and optimistic version locking against stale-plan overwrites.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
import threading
from typing import Any

from .interfaces import ImportReport, OutcomeReceipt, ValidationIssue
from .schemas import (
    ActionOption,
    Approval,
    ContractError,
    ControllerInput,
    Event,
    Evidence,
    ExceptionCase,
    MetricComponent,
    Outcome,
    Plan,
    RepairTicket,
    RiskEstimate,
    RunResult,
    StockSnapshot,
    VerifiedFinding,
)
from .storage import (
    DEFAULT_CONFIG_VERSION,
    STORAGE_SCHEMA_VERSION,
    CalibrationState,
    ConfigurationRecord,
    ConflictError,
    ImportKind,
    ModelReference,
    NotFoundError,
    RecordMetadata,
    StaleStateError,
    StorageValidationError,
    StorageVersionError,
    StoredApproval,
    StoredCase,
    StoredImport,
    StoredOutcome,
    StoredPlan,
    StoredRunResult,
    canonical_json,
    config_digest,
    ensure_nonblank,
    ensure_utc,
    format_utc,
    freeze_mapping,
    parse_utc,
    resolve_db_path,
    utc_now,
)

_DDL_V1 = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS configurations (
    workspace_id TEXT NOT NULL,
    config_version TEXT NOT NULL,
    name TEXT NOT NULL,
    settings_json TEXT NOT NULL,
    config_hash TEXT NOT NULL,
    synthetic INTEGER NOT NULL CHECK (synthetic IN (0, 1)),
    estimate_source TEXT NOT NULL,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, config_version)
);

CREATE TABLE IF NOT EXISTS model_references (
    workspace_id TEXT NOT NULL,
    model_version TEXT NOT NULL,
    feature_version TEXT NOT NULL,
    model_family TEXT NOT NULL,
    calibration TEXT NOT NULL CHECK (calibration IN ('unchecked', 'synthetic_validation', 'field_validation')),
    threshold REAL CHECK (threshold IS NULL OR (threshold >= 0.0 AND threshold <= 1.0)),
    artifact_uri TEXT,
    artifact_sha256 TEXT,
    synthetic INTEGER NOT NULL CHECK (synthetic IN (0, 1)),
    details_json TEXT NOT NULL,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, model_version)
);

CREATE TABLE IF NOT EXISTS import_batches (
    workspace_id TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('events', 'snapshots')),
    input_version TEXT NOT NULL,
    accepted_rows INTEGER NOT NULL CHECK (accepted_rows >= 0),
    duplicate_rows INTEGER NOT NULL CHECK (duplicate_rows >= 0),
    source_checksum TEXT,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, batch_id)
);

CREATE TABLE IF NOT EXISTS import_issues (
    workspace_id TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    field TEXT NOT NULL,
    code TEXT NOT NULL,
    message TEXT NOT NULL,
    row_number INTEGER,
    severity TEXT NOT NULL CHECK (severity IN ('error', 'warning')),
    schema_version TEXT NOT NULL,
    PRIMARY KEY (workspace_id, batch_id, position),
    FOREIGN KEY (workspace_id, batch_id) REFERENCES import_batches(workspace_id, batch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS events (
    workspace_id TEXT NOT NULL,
    event_id TEXT NOT NULL,
    origin_batch_id TEXT NOT NULL,
    sku TEXT NOT NULL,
    lot TEXT NOT NULL,
    location TEXT NOT NULL,
    unit TEXT NOT NULL,
    effective_at TEXT NOT NULL,
    available_at TEXT NOT NULL,
    source TEXT NOT NULL,
    synthetic INTEGER NOT NULL CHECK (synthetic IN (0, 1)),
    device_id TEXT,
    transaction_id TEXT,
    event_type TEXT NOT NULL,
    quantity REAL,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, event_id),
    FOREIGN KEY (workspace_id, origin_batch_id) REFERENCES import_batches(workspace_id, batch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS stock_snapshots (
    workspace_id TEXT NOT NULL,
    snapshot_id TEXT NOT NULL,
    origin_batch_id TEXT NOT NULL,
    sku TEXT NOT NULL,
    lot TEXT NOT NULL,
    location TEXT NOT NULL,
    unit TEXT NOT NULL,
    effective_at TEXT NOT NULL,
    available_at TEXT NOT NULL,
    source TEXT NOT NULL,
    synthetic INTEGER NOT NULL CHECK (synthetic IN (0, 1)),
    device_id TEXT,
    transaction_id TEXT,
    recorded_quantity REAL NOT NULL,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, snapshot_id),
    FOREIGN KEY (workspace_id, origin_batch_id) REFERENCES import_batches(workspace_id, batch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS import_batch_observations (
    workspace_id TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    kind TEXT NOT NULL CHECK (kind IN ('events', 'snapshots')),
    observation_id TEXT NOT NULL,
    PRIMARY KEY (workspace_id, batch_id, position),
    FOREIGN KEY (workspace_id, batch_id) REFERENCES import_batches(workspace_id, batch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS cases (
    workspace_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version >= 1),
    sku TEXT NOT NULL,
    lot TEXT NOT NULL,
    location TEXT NOT NULL,
    concern TEXT NOT NULL,
    assessed_at TEXT NOT NULL,
    review_due_at TEXT NOT NULL,
    critical_reason TEXT,
    status TEXT NOT NULL CHECK (status IN (
        'open', 'planned', 'approved', 'in_progress', 'deferred',
        'rejected', 'failed', 'resolved', 'reopened'
    )),
    missing_fields_json TEXT NOT NULL,
    risk_probability REAL CHECK (risk_probability IS NULL OR (risk_probability >= 0.0 AND risk_probability <= 1.0)),
    risk_model_version TEXT,
    risk_feature_version TEXT NOT NULL,
    risk_calibration TEXT NOT NULL CHECK (risk_calibration IN ('unchecked', 'synthetic_validation', 'field_validation')),
    risk_unavailable_reason TEXT,
    risk_schema_version TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, case_id)
);

CREATE TABLE IF NOT EXISTS case_evidence (
    workspace_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    evidence_id TEXT NOT NULL,
    observation_id TEXT NOT NULL,
    available_at TEXT NOT NULL,
    evidence_group TEXT NOT NULL CHECK (evidence_group IN ('device_process', 'location', 'inventory_state', 'unknown')),
    source_id TEXT,
    schema_version TEXT NOT NULL,
    PRIMARY KEY (workspace_id, case_id, position),
    FOREIGN KEY (workspace_id, case_id) REFERENCES cases(workspace_id, case_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_heads (
    workspace_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    current_version INTEGER NOT NULL CHECK (current_version >= 1),
    shift_id TEXT NOT NULL,
    is_stale INTEGER NOT NULL CHECK (is_stale IN (0, 1)),
    stale_reason TEXT,
    stale_at TEXT,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, plan_id)
);

CREATE TABLE IF NOT EXISTS plans (
    workspace_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version >= 1),
    shift_id TEXT NOT NULL,
    as_of TEXT NOT NULL,
    input_version TEXT NOT NULL,
    model_version TEXT,
    config_version TEXT NOT NULL,
    available_minutes REAL NOT NULL CHECK (available_minutes >= 0.0),
    audit_reserve_minutes REAL NOT NULL CHECK (audit_reserve_minutes >= 0.0),
    unserved_mandatory_ids_json TEXT NOT NULL,
    shortfall_minutes REAL NOT NULL CHECK (shortfall_minutes >= 0.0),
    solver_status TEXT NOT NULL CHECK (solver_status IN ('optimal', 'feasible', 'fallback', 'failed')),
    is_stale INTEGER NOT NULL CHECK (is_stale IN (0, 1)),
    stale_reason TEXT,
    stale_at TEXT,
    superseded_by_version INTEGER,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, plan_id, version)
);

CREATE TABLE IF NOT EXISTS plan_actions (
    workspace_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    plan_version INTEGER NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    action_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('verify', 'count', 'relocate', 'defer', 'process_repair')),
    planned_minutes REAL NOT NULL CHECK (planned_minutes >= 0.0),
    follow_up_minutes REAL NOT NULL CHECK (follow_up_minutes >= 0.0),
    reserved_minutes REAL NOT NULL CHECK (reserved_minutes >= 0.0),
    expected_loss_reduction REAL,
    disruption_lkr REAL NOT NULL CHECK (disruption_lkr >= 0.0),
    estimate_source TEXT NOT NULL,
    confirmed_checks_json TEXT NOT NULL,
    ineligible_reason TEXT,
    ticket_id TEXT,
    defer_reason TEXT,
    review_due_at TEXT,
    schema_version TEXT NOT NULL,
    PRIMARY KEY (workspace_id, plan_id, plan_version, position),
    UNIQUE (workspace_id, plan_id, plan_version, action_id),
    FOREIGN KEY (workspace_id, plan_id, plan_version) REFERENCES plans(workspace_id, plan_id, version) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_tickets (
    workspace_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    plan_version INTEGER NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    ticket_id TEXT NOT NULL,
    finding_outcome_id TEXT NOT NULL,
    finding_case_id TEXT NOT NULL,
    finding_verified_at TEXT NOT NULL,
    finding_source TEXT NOT NULL,
    finding_text TEXT NOT NULL,
    finding_schema_version TEXT NOT NULL,
    duration_minutes REAL NOT NULL CHECK (duration_minutes >= 0.0),
    cost_lkr REAL NOT NULL CHECK (cost_lkr >= 0.0),
    estimate_source TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    PRIMARY KEY (workspace_id, plan_id, plan_version, position),
    UNIQUE (workspace_id, plan_id, plan_version, ticket_id),
    FOREIGN KEY (workspace_id, plan_id, plan_version) REFERENCES plans(workspace_id, plan_id, version) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS approvals (
    workspace_id TEXT NOT NULL,
    approval_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    plan_version INTEGER NOT NULL,
    action_id TEXT NOT NULL,
    supervisor_id TEXT NOT NULL,
    decided_at TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('approve', 'reject')),
    reason TEXT,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, approval_id),
    UNIQUE (workspace_id, plan_id, plan_version, action_id),
    FOREIGN KEY (workspace_id, plan_id, plan_version, action_id)
        REFERENCES plan_actions(workspace_id, plan_id, plan_version, action_id)
);

CREATE TABLE IF NOT EXISTS outcomes (
    workspace_id TEXT NOT NULL,
    outcome_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    approval_id TEXT NOT NULL,
    completed_at TEXT NOT NULL,
    actual_minutes REAL NOT NULL CHECK (actual_minutes >= 0.0),
    status TEXT NOT NULL CHECK (status IN ('resolved', 'unresolved', 'failed')),
    released_minutes REAL NOT NULL CHECK (released_minutes >= 0.0),
    replan_required INTEGER NOT NULL CHECK (replan_required IN (0, 1)),
    receipt_schema_version TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, outcome_id),
    UNIQUE (workspace_id, approval_id),
    FOREIGN KEY (workspace_id, case_id) REFERENCES cases(workspace_id, case_id),
    FOREIGN KEY (workspace_id, approval_id) REFERENCES approvals(workspace_id, approval_id)
);

CREATE TABLE IF NOT EXISTS verified_findings (
    workspace_id TEXT NOT NULL,
    outcome_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    verified_at TEXT NOT NULL,
    source TEXT NOT NULL,
    finding TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, outcome_id),
    FOREIGN KEY (workspace_id, outcome_id) REFERENCES outcomes(workspace_id, outcome_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS experiment_runs (
    workspace_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    policy TEXT NOT NULL,
    scenario_version TEXT NOT NULL,
    seed INTEGER NOT NULL,
    config_version TEXT NOT NULL,
    model_version TEXT,
    synthetic INTEGER NOT NULL CHECK (synthetic = 1),
    runtime_seconds REAL NOT NULL CHECK (runtime_seconds >= 0.0),
    status TEXT NOT NULL CHECK (status IN ('complete', 'incomplete', 'failed')),
    failure_reason TEXT,
    payload_digest TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    storage_schema_version INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, run_id)
);

CREATE TABLE IF NOT EXISTS experiment_metric_components (
    workspace_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 0),
    name TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    PRIMARY KEY (workspace_id, run_id, position),
    FOREIGN KEY (workspace_id, run_id) REFERENCES experiment_runs(workspace_id, run_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_events_available ON events(workspace_id, available_at, event_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_available ON stock_snapshots(workspace_id, available_at, snapshot_id);
CREATE INDEX IF NOT EXISTS idx_findings_verified ON verified_findings(workspace_id, verified_at, outcome_id);
CREATE INDEX IF NOT EXISTS idx_plans_shift ON plans(workspace_id, shift_id, plan_id, version);
CREATE INDEX IF NOT EXISTS idx_runs_lookup ON experiment_runs(workspace_id, policy, scenario_version, seed);
"""


def _digest(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _float_or_none(value: float | int | None) -> float | None:
    return None if value is None else float(value)


def _event_payload(event: Event) -> dict[str, Any]:
    return {
        "schema_version": event.schema_version,
        "event_id": event.event_id,
        "event_type": event.event_type,
        "quantity": _float_or_none(event.quantity),
        "sku": event.sku,
        "lot": event.lot,
        "location": event.location,
        "unit": event.unit,
        "effective_at": format_utc(event.effective_at, "effective_at"),
        "available_at": format_utc(event.available_at, "available_at"),
        "source": event.source,
        "synthetic": event.synthetic,
        "device_id": event.device_id,
        "transaction_id": event.transaction_id,
    }


def _snapshot_payload(snapshot: StockSnapshot) -> dict[str, Any]:
    return {
        "schema_version": snapshot.schema_version,
        "snapshot_id": snapshot.snapshot_id,
        "recorded_quantity": float(snapshot.recorded_quantity),
        "sku": snapshot.sku,
        "lot": snapshot.lot,
        "location": snapshot.location,
        "unit": snapshot.unit,
        "effective_at": format_utc(snapshot.effective_at, "effective_at"),
        "available_at": format_utc(snapshot.available_at, "available_at"),
        "source": snapshot.source,
        "synthetic": snapshot.synthetic,
        "device_id": snapshot.device_id,
        "transaction_id": snapshot.transaction_id,
    }


def _case_payload(case: ExceptionCase) -> dict[str, Any]:
    return {
        "schema_version": case.schema_version,
        "case_id": case.case_id,
        "sku": case.sku,
        "lot": case.lot,
        "location": case.location,
        "concern": case.concern,
        "assessed_at": format_utc(case.assessed_at, "assessed_at"),
        "review_due_at": format_utc(case.review_due_at, "review_due_at"),
        "critical_reason": case.critical_reason,
        "status": case.status,
        "evidence": [
            {
                "schema_version": e.schema_version,
                "evidence_id": e.evidence_id,
                "observation_id": e.observation_id,
                "available_at": format_utc(e.available_at, "available_at"),
                "group": e.group,
                "source_id": e.source_id,
            }
            for e in case.evidence
        ],
        "missing_fields": list(case.missing_fields),
        "risk": {
            "schema_version": case.risk.schema_version,
            "probability": _float_or_none(case.risk.probability),
            "model_version": case.risk.model_version,
            "feature_version": case.risk.feature_version,
            "calibration": case.risk.calibration,
            "unavailable_reason": case.risk.unavailable_reason,
        },
    }


def _plan_payload(plan: Plan) -> dict[str, Any]:
    return {
        "schema_version": plan.schema_version,
        "plan_id": plan.plan_id,
        "version": plan.version,
        "shift_id": plan.shift_id,
        "as_of": format_utc(plan.as_of, "as_of"),
        "input_version": plan.input_version,
        "model_version": plan.model_version,
        "config_version": plan.config_version,
        "available_minutes": float(plan.available_minutes),
        "audit_reserve_minutes": float(plan.audit_reserve_minutes),
        "unserved_mandatory_ids": list(plan.unserved_mandatory_ids),
        "shortfall_minutes": float(plan.shortfall_minutes),
        "solver_status": plan.solver_status,
        "actions": [
            {
                "schema_version": a.schema_version,
                "action_id": a.action_id,
                "case_id": a.case_id,
                "kind": a.kind,
                "planned_minutes": float(a.planned_minutes),
                "follow_up_minutes": float(a.follow_up_minutes),
                "reserved_minutes": float(a.reserved_minutes),
                "expected_loss_reduction": _float_or_none(a.expected_loss_reduction),
                "disruption_lkr": float(a.disruption_lkr),
                "estimate_source": a.estimate_source,
                "confirmed_checks": list(a.confirmed_checks),
                "ineligible_reason": a.ineligible_reason,
                "ticket_id": a.ticket_id,
                "defer_reason": a.defer_reason,
                "review_due_at": None
                if a.review_due_at is None
                else format_utc(a.review_due_at, "review_due_at"),
            }
            for a in plan.actions
        ],
        "tickets": [
            {
                "schema_version": t.schema_version,
                "ticket_id": t.ticket_id,
                "duration_minutes": float(t.duration_minutes),
                "cost_lkr": float(t.cost_lkr),
                "estimate_source": t.estimate_source,
                "finding": {
                    "schema_version": t.finding.schema_version,
                    "outcome_id": t.finding.outcome_id,
                    "case_id": t.finding.case_id,
                    "verified_at": format_utc(t.finding.verified_at, "verified_at"),
                    "source": t.finding.source,
                    "finding": t.finding.finding,
                },
            }
            for t in plan.tickets
        ],
    }


def _approval_payload(approval: Approval, reason: str | None) -> dict[str, Any]:
    return {
        "schema_version": approval.schema_version,
        "approval_id": approval.approval_id,
        "plan_id": approval.plan_id,
        "plan_version": approval.plan_version,
        "action_id": approval.action_id,
        "supervisor_id": approval.supervisor_id,
        "decided_at": format_utc(approval.decided_at, "decided_at"),
        "decision": approval.decision,
        "reason": reason,
    }


def _outcome_payload(outcome: Outcome, receipt: OutcomeReceipt | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "schema_version": outcome.schema_version,
        "outcome_id": outcome.outcome_id,
        "case_id": outcome.case_id,
        "approval": _approval_payload(outcome.approval, None),
        "completed_at": format_utc(outcome.completed_at, "completed_at"),
        "actual_minutes": float(outcome.actual_minutes),
        "status": outcome.status,
        "finding": None
        if outcome.finding is None
        else {
            "schema_version": outcome.finding.schema_version,
            "outcome_id": outcome.finding.outcome_id,
            "case_id": outcome.finding.case_id,
            "verified_at": format_utc(outcome.finding.verified_at, "verified_at"),
            "source": outcome.finding.source,
            "finding": outcome.finding.finding,
        },
    }
    if receipt is not None:
        payload["receipt"] = {
            "schema_version": receipt.schema_version,
            "outcome_id": receipt.outcome_id,
            "released_minutes": float(receipt.released_minutes),
            "replan_required": receipt.replan_required,
        }
    return payload


def _run_payload(run: RunResult) -> dict[str, Any]:
    return {
        "schema_version": run.schema_version,
        "run_id": run.run_id,
        "policy": run.policy,
        "scenario_version": run.scenario_version,
        "seed": run.seed,
        "config_version": run.config_version,
        "model_version": run.model_version,
        "synthetic": run.synthetic,
        "runtime_seconds": float(run.runtime_seconds),
        "status": run.status,
        "failure_reason": run.failure_reason,
        "components": [
            {
                "schema_version": c.schema_version,
                "name": c.name,
                "value": float(c.value),
                "unit": c.unit,
            }
            for c in run.components
        ],
    }


class SQLiteStateStore:
    """SQLite-backed implementation of `StateStore` with versioned state and transactions."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        *,
        workspace_id: str = "default",
        busy_timeout_ms: int = 5000,
    ) -> None:
        self._workspace_id = ensure_nonblank(workspace_id, "workspace_id")
        if type(busy_timeout_ms) is not int or busy_timeout_ms < 0:
            raise StorageValidationError("invalid_timeout", "busy_timeout_ms must be a non-negative integer")
        resolved = resolve_db_path(db_path)
        self._db_target = str(resolved)
        is_memory = self._db_target == ":memory:" or self._db_target.startswith("file::memory:")
        if not is_memory:
            Path(self._db_target).parent.mkdir(parents=True, exist_ok=True)

        self._lock = threading.RLock()
        self._tx_depth = 0
        self._closed = False
        self._conn = sqlite3.connect(
            self._db_target,
            isolation_level=None,
            check_same_thread=False,
        )
        self._conn.row_factory = sqlite3.Row
        try:
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._conn.execute(f"PRAGMA busy_timeout = {busy_timeout_ms}")
            if not is_memory:
                self._conn.execute("PRAGMA journal_mode = WAL")
                self._conn.execute("PRAGMA synchronous = FULL")
            self._migrate()
        except Exception:
            self.close()
            raise

    @property
    def db_path(self) -> str:
        """Return the configured SQLite target path or `:memory:`."""
        return self._db_target

    @property
    def workspace_id(self) -> str:
        """Return the workspace isolation identifier for this store handle."""
        return self._workspace_id

    def __enter__(self) -> SQLiteStateStore:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying SQLite connection safely."""
        with self._lock:
            if not self._closed:
                self._closed = True
                self._conn.close()

    def _require_open(self) -> None:
        if self._closed:
            raise StorageValidationError("store_closed", "SQLiteStateStore connection is closed")

    def storage_schema_version(self) -> int:
        with self._lock:
            self._require_open()
            row = self._conn.execute("SELECT MAX(version) AS v FROM schema_migrations").fetchone()
            return 0 if row is None or row["v"] is None else int(row["v"])

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Execute a block atomically using BEGIN IMMEDIATE or nested SAVEPOINT."""
        with self._lock:
            self._require_open()
            depth = self._tx_depth
            if depth == 0:
                self._conn.execute("BEGIN IMMEDIATE")
            else:
                self._conn.execute(f"SAVEPOINT sp_{depth}")
            self._tx_depth = depth + 1
            try:
                yield
            except BaseException:
                try:
                    if depth == 0:
                        self._conn.execute("ROLLBACK")
                    else:
                        self._conn.execute(f"ROLLBACK TO SAVEPOINT sp_{depth}")
                        self._conn.execute(f"RELEASE SAVEPOINT sp_{depth}")
                finally:
                    self._tx_depth = depth
                raise
            else:
                try:
                    if depth == 0:
                        self._conn.execute("COMMIT")
                    else:
                        self._conn.execute(f"RELEASE SAVEPOINT sp_{depth}")
                except BaseException:
                    if depth == 0 and self._conn.in_transaction:
                        self._conn.execute("ROLLBACK")
                    raise
                finally:
                    self._tx_depth = depth

    @contextmanager
    def _read_snapshot(self) -> Iterator[None]:
        """Run multi-query reads against a single consistent SQLite snapshot."""
        with self._lock:
            self._require_open()
            if self._tx_depth > 0:
                yield
                return
            self._conn.execute("BEGIN DEFERRED")
            self._tx_depth = 1
            try:
                yield
            except BaseException:
                try:
                    self._conn.execute("ROLLBACK")
                finally:
                    self._tx_depth = 0
                raise
            else:
                try:
                    self._conn.execute("COMMIT")
                finally:
                    self._tx_depth = 0

    def _migrate(self) -> None:
        user_version = int(self._conn.execute("PRAGMA user_version").fetchone()[0])
        has_migrations = self._conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'schema_migrations'"
        ).fetchone()
        applied_version = 0
        if has_migrations is not None:
            row = self._conn.execute("SELECT MAX(version) AS v FROM schema_migrations").fetchone()
            applied_version = 0 if row is None or row["v"] is None else int(row["v"])
        effective_version = max(user_version, applied_version)
        if effective_version > STORAGE_SCHEMA_VERSION:
            raise StorageVersionError(
                "unsupported_schema_version",
                f"Database schema version {effective_version} exceeds supported version {STORAGE_SCHEMA_VERSION}",
            )
        if effective_version < 1:
            with self.transaction():
                for statement in _DDL_V1.split(";"):
                    ddl = statement.strip()
                    if ddl:
                        self._conn.execute(ddl)
                self._conn.execute(
                    "INSERT INTO schema_migrations (version, applied_at, description) VALUES (?, ?, ?)",
                    (1, format_utc(utc_now()), "SNT-007 initial versioned storage schema"),
                )
                self._conn.execute(f"PRAGMA user_version = {STORAGE_SCHEMA_VERSION}")

    def _now_iso(self, now: datetime | None) -> tuple[datetime, str]:
        instant = utc_now() if now is None else ensure_utc(now, "now")
        return instant, format_utc(instant, "now")

    def _resolve_config_version(self, explicit: str | None) -> str:
        if explicit is not None:
            return ensure_nonblank(explicit, "config_version")
        row = self._conn.execute(
            "SELECT config_version FROM configurations WHERE workspace_id = ? AND is_active = 1",
            (self._workspace_id,),
        ).fetchone()
        if row is not None:
            return str(row["config_version"])
        return DEFAULT_CONFIG_VERSION

    def _metadata_from_row(self, row: sqlite3.Row, *, config_version: str | None = None) -> RecordMetadata:
        return RecordMetadata(
            schema_version=str(row["schema_version"]),
            storage_schema_version=int(row["storage_schema_version"]),
            config_version=str(row["config_version"]) if config_version is None else config_version,
            created_at=parse_utc(row["created_at"], "created_at"),
            updated_at=parse_utc(row["updated_at"], "updated_at"),
            workspace_id=str(row["workspace_id"]),
        )

    # ------------------------------------------------------------------
    # Configurations
    # ------------------------------------------------------------------

    def save_configuration(
        self,
        *,
        config_version: str,
        name: str,
        settings: Mapping[str, Any],
        synthetic: bool,
        estimate_source: str,
        activate: bool = True,
        invalidate_mismatched_plans: bool = True,
        now: datetime | None = None,
    ) -> ConfigurationRecord:
        ensure_nonblank(config_version, "config_version")
        ensure_nonblank(name, "name")
        ensure_nonblank(estimate_source, "estimate_source")
        if type(synthetic) is not bool or type(activate) is not bool or type(invalidate_mismatched_plans) is not bool:
            raise ContractError("activate", "invalid_value")
        frozen = freeze_mapping(settings, field="settings")
        settings_text = canonical_json(dict(frozen), field="settings")
        digest = config_digest(frozen)

        with self.transaction():
            _, now_iso = self._now_iso(now)
            existing = self._conn.execute(
                "SELECT * FROM configurations WHERE workspace_id = ? AND config_version = ?",
                (self._workspace_id, config_version),
            ).fetchone()
            if existing is not None:
                if (
                    existing["config_hash"] != digest
                    or existing["name"] != name
                    or bool(existing["synthetic"]) != synthetic
                    or existing["estimate_source"] != estimate_source
                ):
                    raise ConflictError(
                        "conflicting_config_version",
                        f"Configuration version '{config_version}' already exists with different settings",
                    )
                if activate and not bool(existing["is_active"]):
                    self._conn.execute(
                        "UPDATE configurations SET is_active = 0, updated_at = ? WHERE workspace_id = ? AND is_active = 1",
                        (now_iso, self._workspace_id),
                    )
                    self._conn.execute(
                        "UPDATE configurations SET is_active = 1, updated_at = ? WHERE workspace_id = ? AND config_version = ?",
                        (now_iso, self._workspace_id, config_version),
                    )
            else:
                if activate:
                    self._conn.execute(
                        "UPDATE configurations SET is_active = 0, updated_at = ? WHERE workspace_id = ? AND is_active = 1",
                        (now_iso, self._workspace_id),
                    )
                self._conn.execute(
                    """
                    INSERT INTO configurations (
                        workspace_id, config_version, name, settings_json, config_hash,
                        synthetic, estimate_source, is_active, schema_version,
                        storage_schema_version, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._workspace_id,
                        config_version,
                        name,
                        settings_text,
                        digest,
                        int(synthetic),
                        estimate_source,
                        int(activate),
                        "snt-004.draft1",
                        STORAGE_SCHEMA_VERSION,
                        now_iso,
                        now_iso,
                    ),
                )

            if activate and invalidate_mismatched_plans:
                self._invalidate_plans_for_config(config_version, now_iso)

            stored = self.get_configuration(config_version)
            assert stored is not None
            return stored

    def _invalidate_plan_rows(self, rows: list[sqlite3.Row], reason: str, now_iso: str) -> None:
        for row in rows:
            self._conn.execute(
                """
                UPDATE plan_heads
                SET is_stale = 1, stale_reason = ?, stale_at = ?, updated_at = ?
                WHERE workspace_id = ? AND plan_id = ?
                """,
                (reason, now_iso, now_iso, self._workspace_id, row["plan_id"]),
            )
            self._conn.execute(
                """
                UPDATE plans
                SET is_stale = 1, stale_reason = ?, stale_at = ?, updated_at = ?
                WHERE workspace_id = ? AND plan_id = ? AND version = ?
                """,
                (reason, now_iso, now_iso, self._workspace_id, row["plan_id"], row["version"]),
            )

    def _invalidate_plans_for_config(self, active_config_version: str, now_iso: str) -> None:
        rows = self._conn.execute(
            """
            SELECT p.plan_id, p.version
            FROM plan_heads h
            JOIN plans p
              ON p.workspace_id = h.workspace_id
             AND p.plan_id = h.plan_id
             AND p.version = h.current_version
            WHERE h.workspace_id = ?
              AND h.is_stale = 0
              AND p.config_version != ?
            """,
            (self._workspace_id, active_config_version),
        ).fetchall()
        self._invalidate_plan_rows(rows, f"Configuration changed to {active_config_version}", now_iso)

    def _build_configuration(self, row: sqlite3.Row) -> ConfigurationRecord:
        settings = json.loads(row["settings_json"])
        return ConfigurationRecord(
            config_version=str(row["config_version"]),
            name=str(row["name"]),
            settings=settings,
            config_hash=str(row["config_hash"]),
            synthetic=bool(row["synthetic"]),
            estimate_source=str(row["estimate_source"]),
            is_active=bool(row["is_active"]),
            metadata=self._metadata_from_row(row, config_version=str(row["config_version"])),
        )

    def get_configuration(self, config_version: str) -> ConfigurationRecord | None:
        ensure_nonblank(config_version, "config_version")
        with self._lock:
            self._require_open()
            row = self._conn.execute(
                "SELECT * FROM configurations WHERE workspace_id = ? AND config_version = ?",
                (self._workspace_id, config_version),
            ).fetchone()
            return None if row is None else self._build_configuration(row)

    def get_active_configuration(self) -> ConfigurationRecord | None:
        with self._lock:
            self._require_open()
            row = self._conn.execute(
                "SELECT * FROM configurations WHERE workspace_id = ? AND is_active = 1",
                (self._workspace_id,),
            ).fetchone()
            return None if row is None else self._build_configuration(row)

    def list_configurations(self) -> tuple[ConfigurationRecord, ...]:
        with self._lock:
            self._require_open()
            rows = self._conn.execute(
                "SELECT * FROM configurations WHERE workspace_id = ? ORDER BY created_at, config_version",
                (self._workspace_id,),
            ).fetchall()
            return tuple(self._build_configuration(r) for r in rows)

    # ------------------------------------------------------------------
    # Model references
    # ------------------------------------------------------------------

    def save_model_reference(
        self,
        *,
        model_version: str,
        feature_version: str,
        model_family: str,
        calibration: CalibrationState,
        synthetic: bool,
        threshold: float | None = None,
        artifact_uri: str | None = None,
        artifact_sha256: str | None = None,
        details: Mapping[str, Any] | None = None,
        config_version: str | None = None,
        activate: bool = False,
        invalidate_mismatched_plans: bool = False,
        now: datetime | None = None,
    ) -> ModelReference:
        if type(activate) is not bool or type(invalidate_mismatched_plans) is not bool:
            raise ContractError("activate", "invalid_value")
        frozen_details = freeze_mapping(details, field="details")
        details_text = canonical_json(dict(frozen_details), field="details")

        with self.transaction():
            now_dt, now_iso = self._now_iso(now)
            resolved_cfg = self._resolve_config_version(config_version)
            # Validate via ModelReference dataclass before writing anything.
            candidate = ModelReference(
                model_version=model_version,
                feature_version=feature_version,
                model_family=model_family,
                calibration=calibration,
                threshold=threshold,
                artifact_uri=artifact_uri,
                artifact_sha256=artifact_sha256,
                synthetic=synthetic,
                details=frozen_details,
                is_active=activate,
                metadata=RecordMetadata(
                    config_version=resolved_cfg,
                    created_at=now_dt,
                    updated_at=now_dt,
                    workspace_id=self._workspace_id,
                ),
            )
            digest = _digest(
                {
                    "model_version": candidate.model_version,
                    "feature_version": candidate.feature_version,
                    "model_family": candidate.model_family,
                    "calibration": candidate.calibration,
                    "threshold": candidate.threshold,
                    "artifact_uri": candidate.artifact_uri,
                    "artifact_sha256": candidate.artifact_sha256,
                    "synthetic": candidate.synthetic,
                    "details": dict(candidate.details),
                }
            )
            existing = self._conn.execute(
                "SELECT * FROM model_references WHERE workspace_id = ? AND model_version = ?",
                (self._workspace_id, candidate.model_version),
            ).fetchone()
            if existing is not None:
                if existing["payload_digest"] != digest:
                    raise ConflictError(
                        "conflicting_model_version",
                        f"Model version '{candidate.model_version}' already exists with different attributes",
                    )
                if activate and not bool(existing["is_active"]):
                    self._conn.execute(
                        "UPDATE model_references SET is_active = 0, updated_at = ? WHERE workspace_id = ? AND is_active = 1",
                        (now_iso, self._workspace_id),
                    )
                    self._conn.execute(
                        "UPDATE model_references SET is_active = 1, updated_at = ? WHERE workspace_id = ? AND model_version = ?",
                        (now_iso, self._workspace_id, candidate.model_version),
                    )
            else:
                if activate:
                    self._conn.execute(
                        "UPDATE model_references SET is_active = 0, updated_at = ? WHERE workspace_id = ? AND is_active = 1",
                        (now_iso, self._workspace_id),
                    )
                self._conn.execute(
                    """
                    INSERT INTO model_references (
                        workspace_id, model_version, feature_version, model_family,
                        calibration, threshold, artifact_uri, artifact_sha256,
                        synthetic, details_json, is_active, payload_digest,
                        schema_version, storage_schema_version, config_version,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._workspace_id,
                        candidate.model_version,
                        candidate.feature_version,
                        candidate.model_family,
                        candidate.calibration,
                        candidate.threshold,
                        candidate.artifact_uri,
                        candidate.artifact_sha256,
                        int(candidate.synthetic),
                        details_text,
                        int(activate),
                        digest,
                        candidate.metadata.schema_version,
                        candidate.metadata.storage_schema_version,
                        resolved_cfg,
                        now_iso,
                        now_iso,
                    ),
                )

            if activate and invalidate_mismatched_plans:
                self._invalidate_plans_for_model(candidate.model_version, now_iso)

            stored = self.get_model_reference(candidate.model_version)
            assert stored is not None
            return stored

    def _invalidate_plans_for_model(self, active_model_version: str, now_iso: str) -> None:
        rows = self._conn.execute(
            """
            SELECT p.plan_id, p.version
            FROM plan_heads h
            JOIN plans p
              ON p.workspace_id = h.workspace_id
             AND p.plan_id = h.plan_id
             AND p.version = h.current_version
            WHERE h.workspace_id = ?
              AND h.is_stale = 0
              AND (p.model_version IS NULL OR p.model_version != ?)
            """,
            (self._workspace_id, active_model_version),
        ).fetchall()
        self._invalidate_plan_rows(rows, f"Model reference changed to {active_model_version}", now_iso)

    def _build_model_reference(self, row: sqlite3.Row) -> ModelReference:
        return ModelReference(
            model_version=str(row["model_version"]),
            feature_version=str(row["feature_version"]),
            model_family=str(row["model_family"]),
            calibration=row["calibration"],
            threshold=row["threshold"],
            artifact_uri=row["artifact_uri"],
            artifact_sha256=row["artifact_sha256"],
            synthetic=bool(row["synthetic"]),
            details=json.loads(row["details_json"]),
            is_active=bool(row["is_active"]),
            metadata=self._metadata_from_row(row),
        )

    def get_model_reference(self, model_version: str) -> ModelReference | None:
        ensure_nonblank(model_version, "model_version")
        with self._lock:
            self._require_open()
            row = self._conn.execute(
                "SELECT * FROM model_references WHERE workspace_id = ? AND model_version = ?",
                (self._workspace_id, model_version),
            ).fetchone()
            return None if row is None else self._build_model_reference(row)

    def get_active_model_reference(self) -> ModelReference | None:
        with self._lock:
            self._require_open()
            row = self._conn.execute(
                "SELECT * FROM model_references WHERE workspace_id = ? AND is_active = 1",
                (self._workspace_id,),
            ).fetchone()
            return None if row is None else self._build_model_reference(row)

    def list_model_references(self) -> tuple[ModelReference, ...]:
        with self._lock:
            self._require_open()
            rows = self._conn.execute(
                "SELECT * FROM model_references WHERE workspace_id = ? ORDER BY created_at, model_version",
                (self._workspace_id,),
            ).fetchall()
            return tuple(self._build_model_reference(r) for r in rows)

    # ------------------------------------------------------------------
    # Imports and observed events/snapshots
    # ------------------------------------------------------------------

    def save_import(
        self,
        report: ImportReport,
        *,
        kind: ImportKind,
        events: Sequence[Event] = (),
        snapshots: Sequence[StockSnapshot] = (),
        source_checksum: str | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> StoredImport:
        if not isinstance(report, ImportReport):
            raise StorageValidationError("invalid_report", "report must be an ImportReport")
        if report.input_version is None:
            raise StorageValidationError(
                "unconfirmed_import",
                "Cannot persist an unconfirmed or rejected import with input_version=None",
            )
        if kind not in ("events", "snapshots"):
            raise StorageValidationError("invalid_kind", f"Unsupported import kind '{kind}'")
        if source_checksum is not None:
            ensure_nonblank(source_checksum, "source_checksum")
        if kind == "events":
            if snapshots:
                raise StorageValidationError("mixed_import_kind", "Event import cannot include stock snapshots")
            for item in events:
                if not isinstance(item, Event):
                    raise StorageValidationError("invalid_event", "Expected Event records for kind='events'")
        else:
            if events:
                raise StorageValidationError("mixed_import_kind", "Snapshot import cannot include events")
            for item in snapshots:
                if not isinstance(item, StockSnapshot):
                    raise StorageValidationError("invalid_snapshot", "Expected StockSnapshot records for kind='snapshots'")

        observation_ids = [e.event_id for e in events] if kind == "events" else [s.snapshot_id for s in snapshots]
        batch_digest = _digest(
            {
                "kind": kind,
                "report": {
                    "schema_version": report.schema_version,
                    "batch_id": report.batch_id,
                    "input_version": report.input_version,
                    "accepted_rows": report.accepted_rows,
                    "duplicate_rows": report.duplicate_rows,
                    "issues": [
                        {
                            "schema_version": i.schema_version,
                            "field": i.field,
                            "code": i.code,
                            "message": i.message,
                            "row": i.row,
                            "severity": i.severity,
                        }
                        for i in report.issues
                    ],
                },
                "source_checksum": source_checksum,
                "observations": [_event_payload(e) for e in events]
                if kind == "events"
                else [_snapshot_payload(s) for s in snapshots],
            }
        )

        with self.transaction():
            _, now_iso = self._now_iso(now)
            resolved_cfg = self._resolve_config_version(config_version)
            existing = self._conn.execute(
                "SELECT payload_digest FROM import_batches WHERE workspace_id = ? AND batch_id = ?",
                (self._workspace_id, report.batch_id),
            ).fetchone()
            if existing is not None:
                if existing["payload_digest"] != batch_digest:
                    raise ConflictError(
                        "conflicting_batch_id",
                        f"Import batch '{report.batch_id}' already exists with different payload",
                    )
                stored = self.get_import(report.batch_id)
                assert stored is not None
                return stored

            self._conn.execute(
                """
                INSERT INTO import_batches (
                    workspace_id, batch_id, kind, input_version, accepted_rows,
                    duplicate_rows, source_checksum, payload_digest,
                    schema_version, storage_schema_version, config_version,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    report.batch_id,
                    kind,
                    report.input_version,
                    report.accepted_rows,
                    report.duplicate_rows,
                    source_checksum,
                    batch_digest,
                    report.schema_version,
                    STORAGE_SCHEMA_VERSION,
                    resolved_cfg,
                    now_iso,
                    now_iso,
                ),
            )

            for pos, issue in enumerate(report.issues):
                self._conn.execute(
                    """
                    INSERT INTO import_issues (
                        workspace_id, batch_id, position, field, code, message,
                        row_number, severity, schema_version
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._workspace_id,
                        report.batch_id,
                        pos,
                        issue.field,
                        issue.code,
                        issue.message,
                        issue.row,
                        issue.severity,
                        issue.schema_version,
                    ),
                )

            if kind == "events":
                for event in events:
                    self._upsert_event_idempotent(event, report.batch_id, resolved_cfg, now_iso)
            else:
                for snapshot in snapshots:
                    self._upsert_snapshot_idempotent(snapshot, report.batch_id, resolved_cfg, now_iso)

            for pos, obs_id in enumerate(observation_ids):
                self._conn.execute(
                    """
                    INSERT INTO import_batch_observations (
                        workspace_id, batch_id, position, kind, observation_id
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (self._workspace_id, report.batch_id, pos, kind, obs_id),
                )

            stored = self.get_import(report.batch_id)
            assert stored is not None
            return stored

    def _upsert_event_idempotent(
        self, event: Event, batch_id: str, config_version: str, now_iso: str
    ) -> None:
        digest = _digest(_event_payload(event))
        existing = self._conn.execute(
            "SELECT payload_digest FROM events WHERE workspace_id = ? AND event_id = ?",
            (self._workspace_id, event.event_id),
        ).fetchone()
        if existing is not None:
            if existing["payload_digest"] != digest:
                raise ConflictError(
                    "conflicting_event_id",
                    f"Event ID '{event.event_id}' already exists with different attributes",
                )
            return
        self._conn.execute(
            """
            INSERT INTO events (
                workspace_id, event_id, origin_batch_id, sku, lot, location, unit,
                effective_at, available_at, source, synthetic, device_id, transaction_id,
                event_type, quantity, payload_digest, schema_version,
                storage_schema_version, config_version, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                self._workspace_id,
                event.event_id,
                batch_id,
                event.sku,
                event.lot,
                event.location,
                event.unit,
                format_utc(event.effective_at, "effective_at"),
                format_utc(event.available_at, "available_at"),
                event.source,
                int(event.synthetic),
                event.device_id,
                event.transaction_id,
                event.event_type,
                _float_or_none(event.quantity),
                digest,
                event.schema_version,
                STORAGE_SCHEMA_VERSION,
                config_version,
                now_iso,
                now_iso,
            ),
        )

    def _upsert_snapshot_idempotent(
        self, snapshot: StockSnapshot, batch_id: str, config_version: str, now_iso: str
    ) -> None:
        digest = _digest(_snapshot_payload(snapshot))
        existing = self._conn.execute(
            "SELECT payload_digest FROM stock_snapshots WHERE workspace_id = ? AND snapshot_id = ?",
            (self._workspace_id, snapshot.snapshot_id),
        ).fetchone()
        if existing is not None:
            if existing["payload_digest"] != digest:
                raise ConflictError(
                    "conflicting_snapshot_id",
                    f"Snapshot ID '{snapshot.snapshot_id}' already exists with different attributes",
                )
            return
        self._conn.execute(
            """
            INSERT INTO stock_snapshots (
                workspace_id, snapshot_id, origin_batch_id, sku, lot, location, unit,
                effective_at, available_at, source, synthetic, device_id, transaction_id,
                recorded_quantity, payload_digest, schema_version,
                storage_schema_version, config_version, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                self._workspace_id,
                snapshot.snapshot_id,
                batch_id,
                snapshot.sku,
                snapshot.lot,
                snapshot.location,
                snapshot.unit,
                format_utc(snapshot.effective_at, "effective_at"),
                format_utc(snapshot.available_at, "available_at"),
                snapshot.source,
                int(snapshot.synthetic),
                snapshot.device_id,
                snapshot.transaction_id,
                float(snapshot.recorded_quantity),
                digest,
                snapshot.schema_version,
                STORAGE_SCHEMA_VERSION,
                config_version,
                now_iso,
                now_iso,
            ),
        )

    def _build_event(self, row: sqlite3.Row) -> Event:
        return Event(
            schema_version=row["schema_version"],
            event_id=str(row["event_id"]),
            event_type=str(row["event_type"]),
            quantity=row["quantity"],
            sku=str(row["sku"]),
            lot=str(row["lot"]),
            location=str(row["location"]),
            unit=str(row["unit"]),
            effective_at=parse_utc(row["effective_at"], "effective_at"),
            available_at=parse_utc(row["available_at"], "available_at"),
            source=str(row["source"]),
            synthetic=bool(row["synthetic"]),
            device_id=row["device_id"],
            transaction_id=row["transaction_id"],
        )

    def _build_snapshot(self, row: sqlite3.Row) -> StockSnapshot:
        return StockSnapshot(
            schema_version=row["schema_version"],
            snapshot_id=str(row["snapshot_id"]),
            recorded_quantity=float(row["recorded_quantity"]),
            sku=str(row["sku"]),
            lot=str(row["lot"]),
            location=str(row["location"]),
            unit=str(row["unit"]),
            effective_at=parse_utc(row["effective_at"], "effective_at"),
            available_at=parse_utc(row["available_at"], "available_at"),
            source=str(row["source"]),
            synthetic=bool(row["synthetic"]),
            device_id=row["device_id"],
            transaction_id=row["transaction_id"],
        )

    def _build_import(self, row: sqlite3.Row) -> StoredImport:
        batch_id = str(row["batch_id"])
        issue_rows = self._conn.execute(
            "SELECT * FROM import_issues WHERE workspace_id = ? AND batch_id = ? ORDER BY position",
            (self._workspace_id, batch_id),
        ).fetchall()
        issues = tuple(
            ValidationIssue(
                schema_version=ir["schema_version"],
                field=str(ir["field"]),
                code=str(ir["code"]),
                message=str(ir["message"]),
                row=ir["row_number"],
                severity=ir["severity"],
            )
            for ir in issue_rows
        )
        report = ImportReport(
            schema_version=row["schema_version"],
            batch_id=batch_id,
            input_version=str(row["input_version"]),
            accepted_rows=int(row["accepted_rows"]),
            duplicate_rows=int(row["duplicate_rows"]),
            issues=issues,
        )
        kind: ImportKind = row["kind"]
        if kind == "events":
            obs_rows = self._conn.execute(
                """
                SELECT e.*
                FROM import_batch_observations bo
                JOIN events e
                  ON e.workspace_id = bo.workspace_id
                 AND e.event_id = bo.observation_id
                WHERE bo.workspace_id = ? AND bo.batch_id = ? AND bo.kind = 'events'
                ORDER BY bo.position
                """,
                (self._workspace_id, batch_id),
            ).fetchall()
            events = tuple(self._build_event(r) for r in obs_rows)
            snapshots: tuple[StockSnapshot, ...] = ()
        else:
            obs_rows = self._conn.execute(
                """
                SELECT s.*
                FROM import_batch_observations bo
                JOIN stock_snapshots s
                  ON s.workspace_id = bo.workspace_id
                 AND s.snapshot_id = bo.observation_id
                WHERE bo.workspace_id = ? AND bo.batch_id = ? AND bo.kind = 'snapshots'
                ORDER BY bo.position
                """,
                (self._workspace_id, batch_id),
            ).fetchall()
            events = ()
            snapshots = tuple(self._build_snapshot(r) for r in obs_rows)
        return StoredImport(
            report=report,
            kind=kind,
            events=events,
            snapshots=snapshots,
            source_checksum=row["source_checksum"],
            metadata=self._metadata_from_row(row),
        )

    def get_import(self, batch_id: str) -> StoredImport | None:
        ensure_nonblank(batch_id, "batch_id")
        with self._read_snapshot():
            row = self._conn.execute(
                "SELECT * FROM import_batches WHERE workspace_id = ? AND batch_id = ?",
                (self._workspace_id, batch_id),
            ).fetchone()
            return None if row is None else self._build_import(row)

    def list_imports(self) -> tuple[StoredImport, ...]:
        with self._read_snapshot():
            rows = self._conn.execute(
                "SELECT * FROM import_batches WHERE workspace_id = ? ORDER BY created_at, batch_id",
                (self._workspace_id,),
            ).fetchall()
            return tuple(self._build_import(r) for r in rows)

    def list_events(self, *, as_of: datetime | None = None) -> tuple[Event, ...]:
        with self._read_snapshot():
            if as_of is None:
                rows = self._conn.execute(
                    "SELECT * FROM events WHERE workspace_id = ? ORDER BY available_at, event_id",
                    (self._workspace_id,),
                ).fetchall()
            else:
                as_of_iso = format_utc(as_of, "as_of")
                rows = self._conn.execute(
                    """
                    SELECT * FROM events
                    WHERE workspace_id = ? AND available_at <= ?
                    ORDER BY available_at, event_id
                    """,
                    (self._workspace_id, as_of_iso),
                ).fetchall()
            return tuple(self._build_event(r) for r in rows)

    def list_snapshots(self, *, as_of: datetime | None = None) -> tuple[StockSnapshot, ...]:
        with self._read_snapshot():
            if as_of is None:
                rows = self._conn.execute(
                    "SELECT * FROM stock_snapshots WHERE workspace_id = ? ORDER BY available_at, snapshot_id",
                    (self._workspace_id,),
                ).fetchall()
            else:
                as_of_iso = format_utc(as_of, "as_of")
                rows = self._conn.execute(
                    """
                    SELECT * FROM stock_snapshots
                    WHERE workspace_id = ? AND available_at <= ?
                    ORDER BY available_at, snapshot_id
                    """,
                    (self._workspace_id, as_of_iso),
                ).fetchall()
            return tuple(self._build_snapshot(r) for r in rows)

    def load_controller_input(self, as_of: datetime) -> ControllerInput:
        normalized = ensure_utc(as_of, "as_of")
        with self._read_snapshot():
            return ControllerInput(
                as_of=normalized,
                events=self.list_events(as_of=normalized),
                snapshots=self.list_snapshots(as_of=normalized),
                history=self.list_verified_findings(as_of=normalized),
            )

    # ------------------------------------------------------------------
    # Exception cases
    # ------------------------------------------------------------------

    def save_cases(
        self,
        cases: Sequence[ExceptionCase],
        *,
        expected_versions: Mapping[str, int] | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> tuple[StoredCase, ...]:
        for item in cases:
            if not isinstance(item, ExceptionCase):
                raise StorageValidationError("invalid_case", "Expected ExceptionCase records")

        with self.transaction():
            _, now_iso = self._now_iso(now)
            resolved_cfg = self._resolve_config_version(config_version)
            seen_ids: set[str] = set()
            saved_ids: list[str] = []
            for case in cases:
                if case.case_id in seen_ids:
                    raise StorageValidationError(
                        "duplicate_case_in_batch",
                        f"Case ID '{case.case_id}' appears more than once in the same save_cases call",
                    )
                seen_ids.add(case.case_id)
                expected = None if expected_versions is None else expected_versions.get(case.case_id)
                if expected is not None and (type(expected) is not int or expected < 0):
                    raise StorageValidationError("invalid_expected_version", "expected_version must be >= 0")

                digest = _digest(_case_payload(case))
                existing = self._conn.execute(
                    "SELECT version, payload_digest, created_at FROM cases WHERE workspace_id = ? AND case_id = ?",
                    (self._workspace_id, case.case_id),
                ).fetchone()

                if existing is None:
                    if expected is not None and expected != 0:
                        raise StaleStateError(
                            "stale_case_version",
                            f"Case '{case.case_id}' does not exist yet; expected version {expected}",
                        )
                    self._insert_case(case, version=1, digest=digest, config_version=resolved_cfg, created_at=now_iso, updated_at=now_iso)
                else:
                    current_version = int(existing["version"])
                    if expected is not None and current_version != expected:
                        raise StaleStateError(
                            "stale_case_version",
                            f"Case '{case.case_id}' is at version {current_version}; expected version {expected}",
                        )
                    if existing["payload_digest"] != digest or expected is not None:
                        next_version = current_version + 1
                        self._conn.execute(
                            "DELETE FROM case_evidence WHERE workspace_id = ? AND case_id = ?",
                            (self._workspace_id, case.case_id),
                        )
                        self._conn.execute(
                            """
                            UPDATE cases
                            SET version = ?, sku = ?, lot = ?, location = ?, concern = ?,
                                assessed_at = ?, review_due_at = ?, critical_reason = ?, status = ?,
                                missing_fields_json = ?, risk_probability = ?, risk_model_version = ?,
                                risk_feature_version = ?, risk_calibration = ?, risk_unavailable_reason = ?,
                                risk_schema_version = ?, payload_digest = ?, schema_version = ?,
                                storage_schema_version = ?, config_version = ?, updated_at = ?
                            WHERE workspace_id = ? AND case_id = ?
                            """,
                            (
                                next_version,
                                case.sku,
                                case.lot,
                                case.location,
                                case.concern,
                                format_utc(case.assessed_at, "assessed_at"),
                                format_utc(case.review_due_at, "review_due_at"),
                                case.critical_reason,
                                case.status,
                                canonical_json(list(case.missing_fields), field="missing_fields"),
                                _float_or_none(case.risk.probability),
                                case.risk.model_version,
                                case.risk.feature_version,
                                case.risk.calibration,
                                case.risk.unavailable_reason,
                                case.risk.schema_version,
                                digest,
                                case.schema_version,
                                STORAGE_SCHEMA_VERSION,
                                resolved_cfg,
                                now_iso,
                                self._workspace_id,
                                case.case_id,
                            ),
                        )
                        self._insert_case_evidence(case)
                saved_ids.append(case.case_id)

            return tuple(self._get_case_unlocked(cid) for cid in saved_ids)

    def _insert_case(
        self,
        case: ExceptionCase,
        *,
        version: int,
        digest: str,
        config_version: str,
        created_at: str,
        updated_at: str,
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO cases (
                workspace_id, case_id, version, sku, lot, location, concern,
                assessed_at, review_due_at, critical_reason, status,
                missing_fields_json, risk_probability, risk_model_version,
                risk_feature_version, risk_calibration, risk_unavailable_reason,
                risk_schema_version, payload_digest, schema_version,
                storage_schema_version, config_version, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                self._workspace_id,
                case.case_id,
                version,
                case.sku,
                case.lot,
                case.location,
                case.concern,
                format_utc(case.assessed_at, "assessed_at"),
                format_utc(case.review_due_at, "review_due_at"),
                case.critical_reason,
                case.status,
                canonical_json(list(case.missing_fields), field="missing_fields"),
                _float_or_none(case.risk.probability),
                case.risk.model_version,
                case.risk.feature_version,
                case.risk.calibration,
                case.risk.unavailable_reason,
                case.risk.schema_version,
                digest,
                case.schema_version,
                STORAGE_SCHEMA_VERSION,
                config_version,
                created_at,
                updated_at,
            ),
        )
        self._insert_case_evidence(case)

    def _insert_case_evidence(self, case: ExceptionCase) -> None:
        for pos, evidence in enumerate(case.evidence):
            self._conn.execute(
                """
                INSERT INTO case_evidence (
                    workspace_id, case_id, position, evidence_id, observation_id,
                    available_at, evidence_group, source_id, schema_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    case.case_id,
                    pos,
                    evidence.evidence_id,
                    evidence.observation_id,
                    format_utc(evidence.available_at, "available_at"),
                    evidence.group,
                    evidence.source_id,
                    evidence.schema_version,
                ),
            )

    def _build_case(self, row: sqlite3.Row) -> StoredCase:
        ev_rows = self._conn.execute(
            "SELECT * FROM case_evidence WHERE workspace_id = ? AND case_id = ? ORDER BY position",
            (self._workspace_id, row["case_id"]),
        ).fetchall()
        evidence = tuple(
            Evidence(
                schema_version=er["schema_version"],
                evidence_id=str(er["evidence_id"]),
                observation_id=str(er["observation_id"]),
                available_at=parse_utc(er["available_at"], "available_at"),
                group=er["evidence_group"],
                source_id=er["source_id"],
            )
            for er in ev_rows
        )
        risk = RiskEstimate(
            schema_version=row["risk_schema_version"],
            probability=row["risk_probability"],
            model_version=row["risk_model_version"],
            feature_version=str(row["risk_feature_version"]),
            calibration=row["risk_calibration"],
            unavailable_reason=row["risk_unavailable_reason"],
        )
        case = ExceptionCase(
            schema_version=row["schema_version"],
            case_id=str(row["case_id"]),
            sku=str(row["sku"]),
            lot=str(row["lot"]),
            location=str(row["location"]),
            concern=str(row["concern"]),
            assessed_at=parse_utc(row["assessed_at"], "assessed_at"),
            review_due_at=parse_utc(row["review_due_at"], "review_due_at"),
            critical_reason=row["critical_reason"],
            status=row["status"],
            evidence=evidence,
            missing_fields=tuple(json.loads(row["missing_fields_json"])),
            risk=risk,
        )
        return StoredCase(
            case=case,
            version=int(row["version"]),
            metadata=self._metadata_from_row(row),
        )

    def _get_case_unlocked(self, case_id: str) -> StoredCase:
        row = self._conn.execute(
            "SELECT * FROM cases WHERE workspace_id = ? AND case_id = ?",
            (self._workspace_id, case_id),
        ).fetchone()
        assert row is not None
        return self._build_case(row)

    def get_case(self, case_id: str) -> StoredCase | None:
        ensure_nonblank(case_id, "case_id")
        with self._read_snapshot():
            row = self._conn.execute(
                "SELECT * FROM cases WHERE workspace_id = ? AND case_id = ?",
                (self._workspace_id, case_id),
            ).fetchone()
            return None if row is None else self._build_case(row)

    def list_cases(self, *, status: str | None = None) -> tuple[StoredCase, ...]:
        with self._read_snapshot():
            if status is None:
                rows = self._conn.execute(
                    "SELECT * FROM cases WHERE workspace_id = ? ORDER BY assessed_at, case_id",
                    (self._workspace_id,),
                ).fetchall()
            else:
                ensure_nonblank(status, "status")
                rows = self._conn.execute(
                    "SELECT * FROM cases WHERE workspace_id = ? AND status = ? ORDER BY assessed_at, case_id",
                    (self._workspace_id, status),
                ).fetchall()
            return tuple(self._build_case(r) for r in rows)

    # ------------------------------------------------------------------
    # Versioned plans and stale-plan protection
    # ------------------------------------------------------------------

    def save_plan(
        self,
        plan: Plan,
        *,
        expected_version: int | None = None,
        supersedes_plan_id: str | None = None,
        now: datetime | None = None,
    ) -> StoredPlan:
        if not isinstance(plan, Plan):
            raise StorageValidationError("invalid_plan", "Expected a Plan record")
        if expected_version is not None and (type(expected_version) is not int or expected_version < 0):
            raise StorageValidationError("invalid_expected_version", "expected_version must be >= 0")
        if supersedes_plan_id is not None:
            ensure_nonblank(supersedes_plan_id, "supersedes_plan_id")
            if supersedes_plan_id == plan.plan_id:
                raise StorageValidationError("invalid_supersedes", "supersedes_plan_id must differ from plan_id")

        digest = _digest(_plan_payload(plan))
        with self.transaction():
            _, now_iso = self._now_iso(now)
            head = self._conn.execute(
                "SELECT * FROM plan_heads WHERE workspace_id = ? AND plan_id = ?",
                (self._workspace_id, plan.plan_id),
            ).fetchone()

            if head is None:
                if expected_version is not None and expected_version != 0:
                    raise StaleStateError(
                        "stale_plan_version",
                        f"Plan '{plan.plan_id}' does not exist yet; expected version {expected_version}",
                    )
                self._conn.execute(
                    """
                    INSERT INTO plan_heads (
                        workspace_id, plan_id, current_version, shift_id,
                        is_stale, stale_reason, stale_at, updated_at
                    ) VALUES (?, ?, ?, ?, 0, NULL, NULL, ?)
                    """,
                    (self._workspace_id, plan.plan_id, plan.version, plan.shift_id, now_iso),
                )
            else:
                current_version = int(head["current_version"])
                if expected_version is not None:
                    if current_version != expected_version:
                        raise StaleStateError(
                            "stale_plan_version",
                            f"Plan '{plan.plan_id}' is at version {current_version}; expected version {expected_version}",
                        )
                    if plan.version <= current_version:
                        raise StaleStateError(
                            "stale_plan_version",
                            f"New revision for '{plan.plan_id}' must exceed version {current_version}, got {plan.version}",
                        )
                else:
                    if plan.version < current_version:
                        raise StaleStateError(
                            "stale_plan_version",
                            f"Cannot write stale version {plan.version} of plan '{plan.plan_id}'; current version is {current_version}",
                        )
                    if plan.version == current_version:
                        existing_cur = self._conn.execute(
                            """
                            SELECT payload_digest, is_stale
                            FROM plans
                            WHERE workspace_id = ? AND plan_id = ? AND version = ?
                            """,
                            (self._workspace_id, plan.plan_id, plan.version),
                        ).fetchone()
                        assert existing_cur is not None
                        if existing_cur["payload_digest"] != digest:
                            raise StaleStateError(
                                "plan_version_conflict",
                                f"Plan '{plan.plan_id}' version {plan.version} already exists with different content",
                            )
                        if bool(existing_cur["is_stale"]):
                            raise StaleStateError(
                                "stale_plan_write",
                                f"Plan '{plan.plan_id}' version {plan.version} is already marked stale",
                            )
                        stored = self.get_plan(plan.plan_id, plan.version)
                        assert stored is not None
                        return stored

                # Mark all prior versions of this plan_id stale and superseded.
                prior_reason = f"Superseded by plan version {plan.version}"
                self._conn.execute(
                    """
                    UPDATE plans
                    SET is_stale = 1,
                        stale_reason = COALESCE(stale_reason, ?),
                        stale_at = COALESCE(stale_at, ?),
                        superseded_by_version = COALESCE(superseded_by_version, ?),
                        updated_at = ?
                    WHERE workspace_id = ? AND plan_id = ? AND version < ?
                    """,
                    (
                        prior_reason,
                        now_iso,
                        plan.version,
                        now_iso,
                        self._workspace_id,
                        plan.plan_id,
                        plan.version,
                    ),
                )
                self._conn.execute(
                    """
                    UPDATE plan_heads
                    SET current_version = ?, shift_id = ?, is_stale = 0,
                        stale_reason = NULL, stale_at = NULL, updated_at = ?
                    WHERE workspace_id = ? AND plan_id = ?
                    """,
                    (plan.version, plan.shift_id, now_iso, self._workspace_id, plan.plan_id),
                )

            self._insert_plan_version(plan, digest, now_iso)
            if supersedes_plan_id is not None:
                self._mark_plan_stale_unlocked(
                    supersedes_plan_id,
                    expected_version=None,
                    reason=f"Superseded by plan {plan.plan_id} v{plan.version}",
                    now_iso=now_iso,
                )
            stored = self.get_plan(plan.plan_id, plan.version)
            assert stored is not None
            return stored

    def _insert_plan_version(self, plan: Plan, digest: str, now_iso: str) -> None:
        self._conn.execute(
            """
            INSERT INTO plans (
                workspace_id, plan_id, version, shift_id, as_of, input_version,
                model_version, config_version, available_minutes, audit_reserve_minutes,
                unserved_mandatory_ids_json, shortfall_minutes, solver_status,
                is_stale, stale_reason, stale_at, superseded_by_version,
                payload_digest, schema_version, storage_schema_version,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, NULL, NULL, ?, ?, ?, ?, ?)
            """,
            (
                self._workspace_id,
                plan.plan_id,
                plan.version,
                plan.shift_id,
                format_utc(plan.as_of, "as_of"),
                plan.input_version,
                plan.model_version,
                plan.config_version,
                float(plan.available_minutes),
                float(plan.audit_reserve_minutes),
                canonical_json(list(plan.unserved_mandatory_ids), field="unserved_mandatory_ids"),
                float(plan.shortfall_minutes),
                plan.solver_status,
                digest,
                plan.schema_version,
                STORAGE_SCHEMA_VERSION,
                now_iso,
                now_iso,
            ),
        )
        for pos, action in enumerate(plan.actions):
            self._conn.execute(
                """
                INSERT INTO plan_actions (
                    workspace_id, plan_id, plan_version, position, action_id, case_id,
                    kind, planned_minutes, follow_up_minutes, reserved_minutes,
                    expected_loss_reduction, disruption_lkr, estimate_source,
                    confirmed_checks_json, ineligible_reason, ticket_id, defer_reason,
                    review_due_at, schema_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    plan.plan_id,
                    plan.version,
                    pos,
                    action.action_id,
                    action.case_id,
                    action.kind,
                    float(action.planned_minutes),
                    float(action.follow_up_minutes),
                    float(action.reserved_minutes),
                    _float_or_none(action.expected_loss_reduction),
                    float(action.disruption_lkr),
                    action.estimate_source,
                    canonical_json(list(action.confirmed_checks), field="confirmed_checks"),
                    action.ineligible_reason,
                    action.ticket_id,
                    action.defer_reason,
                    None
                    if action.review_due_at is None
                    else format_utc(action.review_due_at, "review_due_at"),
                    action.schema_version,
                ),
            )
        for pos, ticket in enumerate(plan.tickets):
            self._conn.execute(
                """
                INSERT INTO plan_tickets (
                    workspace_id, plan_id, plan_version, position, ticket_id,
                    finding_outcome_id, finding_case_id, finding_verified_at,
                    finding_source, finding_text, finding_schema_version,
                    duration_minutes, cost_lkr, estimate_source, schema_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    plan.plan_id,
                    plan.version,
                    pos,
                    ticket.ticket_id,
                    ticket.finding.outcome_id,
                    ticket.finding.case_id,
                    format_utc(ticket.finding.verified_at, "verified_at"),
                    ticket.finding.source,
                    ticket.finding.finding,
                    ticket.finding.schema_version,
                    float(ticket.duration_minutes),
                    float(ticket.cost_lkr),
                    ticket.estimate_source,
                    ticket.schema_version,
                ),
            )

    def _mark_plan_stale_unlocked(
        self,
        plan_id: str,
        *,
        expected_version: int | None,
        reason: str,
        now_iso: str,
    ) -> StoredPlan:
        ensure_nonblank(plan_id, "plan_id")
        ensure_nonblank(reason, "reason")
        head = self._conn.execute(
            "SELECT * FROM plan_heads WHERE workspace_id = ? AND plan_id = ?",
            (self._workspace_id, plan_id),
        ).fetchone()
        if head is None:
            raise NotFoundError("plan_not_found", f"Plan '{plan_id}' does not exist")
        current_version = int(head["current_version"])
        if expected_version is not None and current_version != expected_version:
            raise StaleStateError(
                "stale_plan_version",
                f"Plan '{plan_id}' is at version {current_version}; expected version {expected_version}",
            )
        self._conn.execute(
            """
            UPDATE plan_heads
            SET is_stale = 1, stale_reason = ?, stale_at = ?, updated_at = ?
            WHERE workspace_id = ? AND plan_id = ?
            """,
            (reason, now_iso, now_iso, self._workspace_id, plan_id),
        )
        self._conn.execute(
            """
            UPDATE plans
            SET is_stale = 1, stale_reason = ?, stale_at = ?, updated_at = ?
            WHERE workspace_id = ? AND plan_id = ? AND version = ?
            """,
            (reason, now_iso, now_iso, self._workspace_id, plan_id, current_version),
        )
        stored = self.get_plan(plan_id, current_version)
        assert stored is not None
        return stored

    def mark_plan_stale(
        self,
        plan_id: str,
        *,
        expected_version: int | None = None,
        reason: str,
        now: datetime | None = None,
    ) -> StoredPlan:
        if expected_version is not None and (type(expected_version) is not int or expected_version < 1):
            raise StorageValidationError("invalid_expected_version", "expected_version must be >= 1")
        with self.transaction():
            _, now_iso = self._now_iso(now)
            return self._mark_plan_stale_unlocked(
                plan_id,
                expected_version=expected_version,
                reason=reason,
                now_iso=now_iso,
            )

    def _build_plan(self, row: sqlite3.Row, *, current_version: int) -> StoredPlan:
        plan_id = str(row["plan_id"])
        version = int(row["version"])
        action_rows = self._conn.execute(
            """
            SELECT * FROM plan_actions
            WHERE workspace_id = ? AND plan_id = ? AND plan_version = ?
            ORDER BY position
            """,
            (self._workspace_id, plan_id, version),
        ).fetchall()
        actions = tuple(
            ActionOption(
                schema_version=ar["schema_version"],
                action_id=str(ar["action_id"]),
                case_id=str(ar["case_id"]),
                kind=ar["kind"],
                planned_minutes=float(ar["planned_minutes"]),
                follow_up_minutes=float(ar["follow_up_minutes"]),
                reserved_minutes=float(ar["reserved_minutes"]),
                expected_loss_reduction=ar["expected_loss_reduction"],
                disruption_lkr=float(ar["disruption_lkr"]),
                estimate_source=str(ar["estimate_source"]),
                confirmed_checks=tuple(json.loads(ar["confirmed_checks_json"])),
                ineligible_reason=ar["ineligible_reason"],
                ticket_id=ar["ticket_id"],
                defer_reason=ar["defer_reason"],
                review_due_at=None
                if ar["review_due_at"] is None
                else parse_utc(ar["review_due_at"], "review_due_at"),
            )
            for ar in action_rows
        )
        ticket_rows = self._conn.execute(
            """
            SELECT * FROM plan_tickets
            WHERE workspace_id = ? AND plan_id = ? AND plan_version = ?
            ORDER BY position
            """,
            (self._workspace_id, plan_id, version),
        ).fetchall()
        tickets = tuple(
            RepairTicket(
                schema_version=tr["schema_version"],
                ticket_id=str(tr["ticket_id"]),
                finding=VerifiedFinding(
                    schema_version=tr["finding_schema_version"],
                    outcome_id=str(tr["finding_outcome_id"]),
                    case_id=str(tr["finding_case_id"]),
                    verified_at=parse_utc(tr["finding_verified_at"], "verified_at"),
                    source=str(tr["finding_source"]),
                    finding=str(tr["finding_text"]),
                ),
                duration_minutes=float(tr["duration_minutes"]),
                cost_lkr=float(tr["cost_lkr"]),
                estimate_source=str(tr["estimate_source"]),
            )
            for tr in ticket_rows
        )
        plan = Plan(
            schema_version=row["schema_version"],
            plan_id=plan_id,
            version=version,
            shift_id=str(row["shift_id"]),
            as_of=parse_utc(row["as_of"], "as_of"),
            input_version=str(row["input_version"]),
            model_version=row["model_version"],
            config_version=str(row["config_version"]),
            available_minutes=float(row["available_minutes"]),
            audit_reserve_minutes=float(row["audit_reserve_minutes"]),
            actions=actions,
            tickets=tickets,
            unserved_mandatory_ids=tuple(json.loads(row["unserved_mandatory_ids_json"])),
            shortfall_minutes=float(row["shortfall_minutes"]),
            solver_status=row["solver_status"],
        )
        return StoredPlan(
            plan=plan,
            is_current=version == current_version,
            is_stale=bool(row["is_stale"]),
            stale_reason=row["stale_reason"],
            stale_at=None if row["stale_at"] is None else parse_utc(row["stale_at"], "stale_at"),
            superseded_by_version=row["superseded_by_version"],
            metadata=self._metadata_from_row(row, config_version=plan.config_version),
        )

    def get_plan(self, plan_id: str, version: int | None = None) -> StoredPlan | None:
        ensure_nonblank(plan_id, "plan_id")
        with self._read_snapshot():
            head = self._conn.execute(
                "SELECT current_version FROM plan_heads WHERE workspace_id = ? AND plan_id = ?",
                (self._workspace_id, plan_id),
            ).fetchone()
            if head is None:
                return None
            current_version = int(head["current_version"])
            target_version = current_version if version is None else version
            if type(target_version) is not int or target_version < 1:
                raise StorageValidationError("invalid_version", "version must be a positive integer")
            row = self._conn.execute(
                "SELECT * FROM plans WHERE workspace_id = ? AND plan_id = ? AND version = ?",
                (self._workspace_id, plan_id, target_version),
            ).fetchone()
            return None if row is None else self._build_plan(row, current_version=current_version)

    def list_plans(
        self, *, shift_id: str | None = None, include_stale: bool = True
    ) -> tuple[StoredPlan, ...]:
        with self._read_snapshot():
            clauses = ["p.workspace_id = ?"]
            params: list[Any] = [self._workspace_id]
            if shift_id is not None:
                ensure_nonblank(shift_id, "shift_id")
                clauses.append("p.shift_id = ?")
                params.append(shift_id)
            if not include_stale:
                clauses.append("p.is_stale = 0")
            where_sql = " AND ".join(clauses)
            rows = self._conn.execute(
                f"""
                SELECT p.*, h.current_version
                FROM plans p
                JOIN plan_heads h
                  ON h.workspace_id = p.workspace_id
                 AND h.plan_id = p.plan_id
                WHERE {where_sql}
                ORDER BY p.as_of, p.plan_id, p.version
                """,
                params,
            ).fetchall()
            return tuple(self._build_plan(r, current_version=int(r["current_version"])) for r in rows)

    # ------------------------------------------------------------------
    # Approvals
    # ------------------------------------------------------------------

    def save_approval(
        self,
        approval: Approval,
        *,
        reason: str | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> StoredApproval:
        if not isinstance(approval, Approval):
            raise StorageValidationError("invalid_approval", "Expected an Approval record")
        if reason is not None:
            ensure_nonblank(reason, "reason")

        digest = _digest(_approval_payload(approval, reason))
        with self.transaction():
            _, now_iso = self._now_iso(now)
            resolved_cfg = self._resolve_config_version(config_version)

            existing_by_id = self._conn.execute(
                "SELECT payload_digest FROM approvals WHERE workspace_id = ? AND approval_id = ?",
                (self._workspace_id, approval.approval_id),
            ).fetchone()
            if existing_by_id is not None:
                if existing_by_id["payload_digest"] != digest:
                    raise ConflictError(
                        "conflicting_approval_id",
                        f"Approval ID '{approval.approval_id}' already exists with different attributes",
                    )
                stored = self.get_approval(approval.approval_id)
                assert stored is not None
                return stored

            head = self._conn.execute(
                "SELECT current_version, is_stale, stale_reason FROM plan_heads WHERE workspace_id = ? AND plan_id = ?",
                (self._workspace_id, approval.plan_id),
            ).fetchone()
            if head is None:
                raise NotFoundError("plan_not_found", f"Plan '{approval.plan_id}' does not exist")
            plan_row = self._conn.execute(
                "SELECT is_stale, stale_reason FROM plans WHERE workspace_id = ? AND plan_id = ? AND version = ?",
                (self._workspace_id, approval.plan_id, approval.plan_version),
            ).fetchone()
            if plan_row is None:
                raise NotFoundError(
                    "plan_version_not_found",
                    f"Plan '{approval.plan_id}' version {approval.plan_version} does not exist",
                )
            if int(head["current_version"]) != approval.plan_version or bool(plan_row["is_stale"]) or bool(head["is_stale"]):
                raise StaleStateError(
                    "stale_plan_approval",
                    f"Cannot decide action on stale plan '{approval.plan_id}' v{approval.plan_version} "
                    f"(current v{head['current_version']})",
                )

            action_row = self._conn.execute(
                """
                SELECT ineligible_reason FROM plan_actions
                WHERE workspace_id = ? AND plan_id = ? AND plan_version = ? AND action_id = ?
                """,
                (self._workspace_id, approval.plan_id, approval.plan_version, approval.action_id),
            ).fetchone()
            if action_row is None:
                raise NotFoundError(
                    "action_not_found",
                    f"Action '{approval.action_id}' not found in plan '{approval.plan_id}' v{approval.plan_version}",
                )
            if action_row["ineligible_reason"] is not None:
                raise StorageValidationError(
                    "ineligible_action",
                    f"Action '{approval.action_id}' is ineligible: {action_row['ineligible_reason']}",
                )

            existing_for_action = self._conn.execute(
                """
                SELECT approval_id FROM approvals
                WHERE workspace_id = ? AND plan_id = ? AND plan_version = ? AND action_id = ?
                """,
                (self._workspace_id, approval.plan_id, approval.plan_version, approval.action_id),
            ).fetchone()
            if existing_for_action is not None:
                raise ConflictError(
                    "duplicate_action_decision",
                    f"Action '{approval.action_id}' on plan '{approval.plan_id}' v{approval.plan_version} "
                    f"already has approval '{existing_for_action['approval_id']}'",
                )

            self._conn.execute(
                """
                INSERT INTO approvals (
                    workspace_id, approval_id, plan_id, plan_version, action_id,
                    supervisor_id, decided_at, decision, reason, payload_digest,
                    schema_version, storage_schema_version, config_version,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    approval.approval_id,
                    approval.plan_id,
                    approval.plan_version,
                    approval.action_id,
                    approval.supervisor_id,
                    format_utc(approval.decided_at, "decided_at"),
                    approval.decision,
                    reason,
                    digest,
                    approval.schema_version,
                    STORAGE_SCHEMA_VERSION,
                    resolved_cfg,
                    now_iso,
                    now_iso,
                ),
            )
            stored = self.get_approval(approval.approval_id)
            assert stored is not None
            return stored

    def _build_approval(self, row: sqlite3.Row) -> StoredApproval:
        approval = Approval(
            schema_version=row["schema_version"],
            approval_id=str(row["approval_id"]),
            plan_id=str(row["plan_id"]),
            plan_version=int(row["plan_version"]),
            action_id=str(row["action_id"]),
            supervisor_id=str(row["supervisor_id"]),
            decided_at=parse_utc(row["decided_at"], "decided_at"),
            decision=row["decision"],
        )
        return StoredApproval(
            approval=approval,
            reason=row["reason"],
            metadata=self._metadata_from_row(row),
        )

    def get_approval(self, approval_id: str) -> StoredApproval | None:
        ensure_nonblank(approval_id, "approval_id")
        with self._lock:
            self._require_open()
            row = self._conn.execute(
                "SELECT * FROM approvals WHERE workspace_id = ? AND approval_id = ?",
                (self._workspace_id, approval_id),
            ).fetchone()
            return None if row is None else self._build_approval(row)

    def list_approvals(
        self, *, plan_id: str | None = None, plan_version: int | None = None
    ) -> tuple[StoredApproval, ...]:
        with self._lock:
            self._require_open()
            clauses = ["workspace_id = ?"]
            params: list[Any] = [self._workspace_id]
            if plan_id is not None:
                ensure_nonblank(plan_id, "plan_id")
                clauses.append("plan_id = ?")
                params.append(plan_id)
            if plan_version is not None:
                if type(plan_version) is not int or plan_version < 1:
                    raise StorageValidationError("invalid_version", "plan_version must be >= 1")
                clauses.append("plan_version = ?")
                params.append(plan_version)
            where_sql = " AND ".join(clauses)
            rows = self._conn.execute(
                f"SELECT * FROM approvals WHERE {where_sql} ORDER BY decided_at, approval_id",
                params,
            ).fetchall()
            return tuple(self._build_approval(r) for r in rows)

    # ------------------------------------------------------------------
    # Outcomes and verified findings
    # ------------------------------------------------------------------

    def save_outcome(
        self,
        outcome: Outcome,
        *,
        receipt: OutcomeReceipt | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> StoredOutcome:
        if not isinstance(outcome, Outcome):
            raise StorageValidationError("invalid_outcome", "Expected an Outcome record")
        if receipt is not None:
            if not isinstance(receipt, OutcomeReceipt):
                raise StorageValidationError("invalid_receipt", "Expected an OutcomeReceipt record")
            if receipt.outcome_id != outcome.outcome_id:
                raise StorageValidationError("mismatched_receipt", "OutcomeReceipt.outcome_id must match Outcome.outcome_id")

        with self.transaction():
            _, now_iso = self._now_iso(now)
            resolved_cfg = self._resolve_config_version(config_version)

            existing = self._conn.execute(
                "SELECT * FROM outcomes WHERE workspace_id = ? AND outcome_id = ?",
                (self._workspace_id, outcome.outcome_id),
            ).fetchone()
            if existing is not None:
                stored = self.get_outcome(outcome.outcome_id)
                assert stored is not None
                expected_digest = _digest(_outcome_payload(outcome, receipt if receipt is not None else None))
                existing_check = existing["payload_digest"] if receipt is not None else _digest(_outcome_payload(stored.outcome))
                if existing_check != expected_digest:
                    raise ConflictError(
                        "conflicting_outcome_id",
                        f"Outcome ID '{outcome.outcome_id}' already exists with different attributes",
                    )
                return stored

            stored_approval = self.get_approval(outcome.approval.approval_id)
            if stored_approval is None:
                raise NotFoundError(
                    "approval_not_found",
                    f"Approval '{outcome.approval.approval_id}' must be persisted before recording an outcome",
                )
            if stored_approval.approval != outcome.approval:
                raise ConflictError(
                    "approval_mismatch",
                    f"Outcome approval does not match persisted approval '{outcome.approval.approval_id}'",
                )
            if stored_approval.approval.decision != "approve":
                raise StorageValidationError("unapproved_execution", "Cannot record outcome for rejected action")

            case_row = self._conn.execute(
                "SELECT case_id FROM cases WHERE workspace_id = ? AND case_id = ?",
                (self._workspace_id, outcome.case_id),
            ).fetchone()
            if case_row is None:
                raise NotFoundError("case_not_found", f"Case '{outcome.case_id}' does not exist")

            action_row = self._conn.execute(
                """
                SELECT case_id, kind, reserved_minutes, follow_up_minutes, ticket_id
                FROM plan_actions
                WHERE workspace_id = ? AND plan_id = ? AND plan_version = ? AND action_id = ?
                """,
                (
                    self._workspace_id,
                    outcome.approval.plan_id,
                    outcome.approval.plan_version,
                    outcome.approval.action_id,
                ),
            ).fetchone()
            if action_row is None:
                raise NotFoundError(
                    "action_not_found",
                    f"Action '{outcome.approval.action_id}' not found on plan '{outcome.approval.plan_id}'",
                )
            if str(action_row["case_id"]) != outcome.case_id:
                raise StorageValidationError(
                    "case_mismatch",
                    f"Outcome case_id '{outcome.case_id}' does not match planned action case_id '{action_row['case_id']}'",
                )

            dup_approval = self._conn.execute(
                "SELECT outcome_id FROM outcomes WHERE workspace_id = ? AND approval_id = ?",
                (self._workspace_id, outcome.approval.approval_id),
            ).fetchone()
            if dup_approval is not None:
                raise ConflictError(
                    "duplicate_completion",
                    f"Approval '{outcome.approval.approval_id}' already recorded under outcome '{dup_approval['outcome_id']}'",
                )

            computed_receipt = receipt
            if computed_receipt is None:
                reserved = float(action_row["reserved_minutes"])
                if action_row["kind"] == "process_repair" and action_row["ticket_id"] is not None:
                    ticket_row = self._conn.execute(
                        """
                        SELECT duration_minutes FROM plan_tickets
                        WHERE workspace_id = ? AND plan_id = ? AND plan_version = ? AND ticket_id = ?
                        """,
                        (
                            self._workspace_id,
                            outcome.approval.plan_id,
                            outcome.approval.plan_version,
                            action_row["ticket_id"],
                        ),
                    ).fetchone()
                    if ticket_row is not None:
                        reserved = float(ticket_row["duration_minutes"])
                released = max(0.0, reserved - float(outcome.actual_minutes))
                replan_req = bool(
                    released > 0.0
                    or outcome.status != "resolved"
                    or float(action_row["follow_up_minutes"]) > 0.0
                )
                computed_receipt = OutcomeReceipt(
                    outcome_id=outcome.outcome_id,
                    released_minutes=released,
                    replan_required=replan_req,
                )

            digest = _digest(_outcome_payload(outcome, computed_receipt))
            self._conn.execute(
                """
                INSERT INTO outcomes (
                    workspace_id, outcome_id, case_id, approval_id, completed_at,
                    actual_minutes, status, released_minutes, replan_required,
                    receipt_schema_version, payload_digest, schema_version,
                    storage_schema_version, config_version, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    outcome.outcome_id,
                    outcome.case_id,
                    outcome.approval.approval_id,
                    format_utc(outcome.completed_at, "completed_at"),
                    float(outcome.actual_minutes),
                    outcome.status,
                    float(computed_receipt.released_minutes),
                    int(computed_receipt.replan_required),
                    computed_receipt.schema_version,
                    digest,
                    outcome.schema_version,
                    STORAGE_SCHEMA_VERSION,
                    resolved_cfg,
                    now_iso,
                    now_iso,
                ),
            )

            if outcome.finding is not None:
                self._conn.execute(
                    """
                    INSERT INTO verified_findings (
                        workspace_id, outcome_id, case_id, verified_at, source, finding,
                        schema_version, storage_schema_version, config_version,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._workspace_id,
                        outcome.finding.outcome_id,
                        outcome.finding.case_id,
                        format_utc(outcome.finding.verified_at, "verified_at"),
                        outcome.finding.source,
                        outcome.finding.finding,
                        outcome.finding.schema_version,
                        STORAGE_SCHEMA_VERSION,
                        resolved_cfg,
                        now_iso,
                        now_iso,
                    ),
                )

            stored = self.get_outcome(outcome.outcome_id)
            assert stored is not None
            return stored

    def _build_outcome(self, row: sqlite3.Row) -> StoredOutcome:
        approval_row = self._conn.execute(
            "SELECT * FROM approvals WHERE workspace_id = ? AND approval_id = ?",
            (self._workspace_id, row["approval_id"]),
        ).fetchone()
        assert approval_row is not None
        approval = self._build_approval(approval_row).approval

        finding_row = self._conn.execute(
            "SELECT * FROM verified_findings WHERE workspace_id = ? AND outcome_id = ?",
            (self._workspace_id, row["outcome_id"]),
        ).fetchone()
        finding = (
            None
            if finding_row is None
            else VerifiedFinding(
                schema_version=finding_row["schema_version"],
                outcome_id=str(finding_row["outcome_id"]),
                case_id=str(finding_row["case_id"]),
                verified_at=parse_utc(finding_row["verified_at"], "verified_at"),
                source=str(finding_row["source"]),
                finding=str(finding_row["finding"]),
            )
        )
        outcome = Outcome(
            schema_version=row["schema_version"],
            outcome_id=str(row["outcome_id"]),
            case_id=str(row["case_id"]),
            approval=approval,
            completed_at=parse_utc(row["completed_at"], "completed_at"),
            actual_minutes=float(row["actual_minutes"]),
            status=row["status"],
            finding=finding,
        )
        receipt = OutcomeReceipt(
            schema_version=row["receipt_schema_version"],
            outcome_id=str(row["outcome_id"]),
            released_minutes=float(row["released_minutes"]),
            replan_required=bool(row["replan_required"]),
        )
        return StoredOutcome(
            outcome=outcome,
            receipt=receipt,
            metadata=self._metadata_from_row(row),
        )

    def get_outcome(self, outcome_id: str) -> StoredOutcome | None:
        ensure_nonblank(outcome_id, "outcome_id")
        with self._read_snapshot():
            row = self._conn.execute(
                "SELECT * FROM outcomes WHERE workspace_id = ? AND outcome_id = ?",
                (self._workspace_id, outcome_id),
            ).fetchone()
            return None if row is None else self._build_outcome(row)

    def list_outcomes(self, *, case_id: str | None = None) -> tuple[StoredOutcome, ...]:
        with self._read_snapshot():
            if case_id is None:
                rows = self._conn.execute(
                    "SELECT * FROM outcomes WHERE workspace_id = ? ORDER BY completed_at, outcome_id",
                    (self._workspace_id,),
                ).fetchall()
            else:
                ensure_nonblank(case_id, "case_id")
                rows = self._conn.execute(
                    "SELECT * FROM outcomes WHERE workspace_id = ? AND case_id = ? ORDER BY completed_at, outcome_id",
                    (self._workspace_id, case_id),
                ).fetchall()
            return tuple(self._build_outcome(r) for r in rows)

    def list_verified_findings(self, *, as_of: datetime | None = None) -> tuple[VerifiedFinding, ...]:
        with self._lock:
            self._require_open()
            if as_of is None:
                rows = self._conn.execute(
                    "SELECT * FROM verified_findings WHERE workspace_id = ? ORDER BY verified_at, outcome_id",
                    (self._workspace_id,),
                ).fetchall()
            else:
                as_of_iso = format_utc(as_of, "as_of")
                rows = self._conn.execute(
                    """
                    SELECT * FROM verified_findings
                    WHERE workspace_id = ? AND verified_at <= ?
                    ORDER BY verified_at, outcome_id
                    """,
                    (self._workspace_id, as_of_iso),
                ).fetchall()
            return tuple(
                VerifiedFinding(
                    schema_version=r["schema_version"],
                    outcome_id=str(r["outcome_id"]),
                    case_id=str(r["case_id"]),
                    verified_at=parse_utc(r["verified_at"], "verified_at"),
                    source=str(r["source"]),
                    finding=str(r["finding"]),
                )
                for r in rows
            )

    # ------------------------------------------------------------------
    # Experiment runs (kept strictly separate from operational records)
    # ------------------------------------------------------------------

    def save_experiment_run(self, run: RunResult, *, now: datetime | None = None) -> StoredRunResult:
        if not isinstance(run, RunResult):
            raise StorageValidationError("invalid_run_result", "Expected a RunResult record")

        digest = _digest(_run_payload(run))
        with self.transaction():
            _, now_iso = self._now_iso(now)
            existing = self._conn.execute(
                "SELECT payload_digest FROM experiment_runs WHERE workspace_id = ? AND run_id = ?",
                (self._workspace_id, run.run_id),
            ).fetchone()
            if existing is not None:
                if existing["payload_digest"] != digest:
                    raise ConflictError(
                        "conflicting_run_id",
                        f"Experiment run '{run.run_id}' already exists with different attributes",
                    )
                stored = self.get_experiment_run(run.run_id)
                assert stored is not None
                return stored

            self._conn.execute(
                """
                INSERT INTO experiment_runs (
                    workspace_id, run_id, policy, scenario_version, seed,
                    config_version, model_version, synthetic, runtime_seconds,
                    status, failure_reason, payload_digest, schema_version,
                    storage_schema_version, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._workspace_id,
                    run.run_id,
                    run.policy,
                    run.scenario_version,
                    run.seed,
                    run.config_version,
                    run.model_version,
                    int(run.synthetic),
                    float(run.runtime_seconds),
                    run.status,
                    run.failure_reason,
                    digest,
                    run.schema_version,
                    STORAGE_SCHEMA_VERSION,
                    now_iso,
                    now_iso,
                ),
            )
            for pos, comp in enumerate(run.components):
                self._conn.execute(
                    """
                    INSERT INTO experiment_metric_components (
                        workspace_id, run_id, position, name, value, unit, schema_version
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._workspace_id,
                        run.run_id,
                        pos,
                        comp.name,
                        float(comp.value),
                        comp.unit,
                        comp.schema_version,
                    ),
                )

            stored = self.get_experiment_run(run.run_id)
            assert stored is not None
            return stored

    def _build_experiment_run(self, row: sqlite3.Row) -> StoredRunResult:
        comp_rows = self._conn.execute(
            """
            SELECT * FROM experiment_metric_components
            WHERE workspace_id = ? AND run_id = ?
            ORDER BY position
            """,
            (self._workspace_id, row["run_id"]),
        ).fetchall()
        components = tuple(
            MetricComponent(
                schema_version=cr["schema_version"],
                name=str(cr["name"]),
                value=float(cr["value"]),
                unit=str(cr["unit"]),
            )
            for cr in comp_rows
        )
        run = RunResult(
            schema_version=row["schema_version"],
            run_id=str(row["run_id"]),
            policy=str(row["policy"]),
            scenario_version=str(row["scenario_version"]),
            seed=int(row["seed"]),
            config_version=str(row["config_version"]),
            model_version=row["model_version"],
            synthetic=bool(row["synthetic"]),
            runtime_seconds=float(row["runtime_seconds"]),
            components=components,
            status=row["status"],
            failure_reason=row["failure_reason"],
        )
        return StoredRunResult(
            run=run,
            metadata=self._metadata_from_row(row, config_version=run.config_version),
        )

    def get_experiment_run(self, run_id: str) -> StoredRunResult | None:
        ensure_nonblank(run_id, "run_id")
        with self._read_snapshot():
            row = self._conn.execute(
                "SELECT * FROM experiment_runs WHERE workspace_id = ? AND run_id = ?",
                (self._workspace_id, run_id),
            ).fetchone()
            return None if row is None else self._build_experiment_run(row)

    def list_experiment_runs(
        self, *, policy: str | None = None, scenario_version: str | None = None
    ) -> tuple[StoredRunResult, ...]:
        with self._read_snapshot():
            clauses = ["workspace_id = ?"]
            params: list[Any] = [self._workspace_id]
            if policy is not None:
                ensure_nonblank(policy, "policy")
                clauses.append("policy = ?")
                params.append(policy)
            if scenario_version is not None:
                ensure_nonblank(scenario_version, "scenario_version")
                clauses.append("scenario_version = ?")
                params.append(scenario_version)
            where_sql = " AND ".join(clauses)
            rows = self._conn.execute(
                f"SELECT * FROM experiment_runs WHERE {where_sql} ORDER BY created_at, run_id",
                params,
            ).fetchall()
            return tuple(self._build_experiment_run(r) for r in rows)

    # ------------------------------------------------------------------
    # Operational reset (preserves saved benchmark evidence & configs)
    # ------------------------------------------------------------------

    def reset_operational_state(self) -> None:
        """Clear operational records for this workspace while keeping benchmark runs, configs, and models."""
        with self.transaction():
            for table in (
                "verified_findings",
                "outcomes",
                "approvals",
                "plan_tickets",
                "plan_actions",
                "plans",
                "plan_heads",
                "case_evidence",
                "cases",
                "import_batch_observations",
                "events",
                "stock_snapshots",
                "import_issues",
                "import_batches",
            ):
                self._conn.execute(
                    f"DELETE FROM {table} WHERE workspace_id = ?",
                    (self._workspace_id,),
                )
