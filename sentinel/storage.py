"""Storage interface, versioned envelopes, and validation semantics for SNT-007.

Defines the replaceable persistence contract (`StateStore`) so local SQLite can
be swapped for another backend without changing application services.
Persistable records are explicitly separated from transient UI session state.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
from types import MappingProxyType
from typing import Any, Literal, Protocol, runtime_checkable

from .interfaces import ImportReport, OutcomeReceipt
from .schemas import (
    Approval,
    ContractError,
    ControllerInput,
    Event,
    ExceptionCase,
    Outcome,
    Plan,
    RunResult,
    StockSnapshot,
    VerifiedFinding,
)

SCHEMA_VERSION = "snt-004.draft1"
STORAGE_SCHEMA_VERSION = 1
DEFAULT_CONFIG_VERSION = "unconfigured"
ENV_DB_PATH = "SENTINEL_DB_PATH"
DEFAULT_DB_PATH = Path("data/local/sentinel.sqlite3")

CalibrationState = Literal["unchecked", "synthetic_validation", "field_validation"]
ImportKind = Literal["events", "snapshots"]


class StorageError(Exception):
    """Base error raised for storage invariant, version, or I/O failures."""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}")


class StorageValidationError(StorageError):
    """Raised when storage inputs violate structural or contract rules."""


class StorageVersionError(StorageError):
    """Raised when the underlying database schema version is incompatible."""


class NotFoundError(StorageError):
    """Raised when a required persisted record or version does not exist."""


class ConflictError(StorageError):
    """Raised on conflicting reuse of a stable ID or duplicate completion."""


class StaleStateError(StorageError):
    """Raised when writing to or approving a stale/superseded state version."""


def resolve_db_path(db_path: str | Path | None = None) -> str | Path:
    """Resolve the configured SQLite database path without reading secrets."""
    if db_path is not None:
        return db_path
    env_value = os.environ.get(ENV_DB_PATH, "").strip()
    if env_value:
        return Path(env_value)
    return DEFAULT_DB_PATH


def ensure_nonblank(value: Any, field: str) -> str:
    """Validate a non-empty string field using SNT-004 contract semantics."""
    if type(value) is not str or not value.strip():
        raise ContractError(field, "invalid_value")
    return value


def ensure_utc(value: Any, field: str = "timestamp") -> datetime:
    """Validate a timezone-aware datetime and normalize it to UTC."""
    if type(value) is not datetime or value.utcoffset() is None:
        raise ContractError(field, "invalid_value")
    return value.astimezone(UTC)


def format_utc(value: datetime, field: str = "timestamp") -> str:
    """Format a UTC datetime with fixed precision so ISO strings sort chronologically."""
    normalized = ensure_utc(value, field)
    return normalized.strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def parse_utc(raw: str, field: str = "timestamp") -> datetime:
    """Parse a stored ISO-8601 timestamp back into a UTC datetime."""
    parsed = datetime.fromisoformat(raw)
    return ensure_utc(parsed, field)


def utc_now() -> datetime:
    """Return the current instant in UTC."""
    return datetime.now(UTC)


def _validate_json_value(value: Any, field: str) -> Any:
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise StorageValidationError("non_finite_value", f"{field} contains a non-finite float")
        return value
    if isinstance(value, Mapping):
        clean: dict[str, Any] = {}
        for key, item in value.items():
            if type(key) is not str or not key.strip():
                raise StorageValidationError("invalid_key", f"{field} mapping keys must be non-blank strings")
            clean[key] = _validate_json_value(item, f"{field}.{key}")
        return clean
    if isinstance(value, (list, tuple)):
        return [_validate_json_value(item, f"{field}[]") for item in value]
    raise StorageValidationError(
        "unserializable_value",
        f"{field} contains unsupported type {type(value).__name__}",
    )


def canonical_json(data: Any, *, field: str = "payload") -> str:
    """Serialize validated JSON-compatible data deterministically."""
    clean = _validate_json_value(data, field)
    return json.dumps(clean, sort_keys=True, separators=(",", ":"), allow_nan=False)


def freeze_mapping(data: Mapping[str, Any] | None, *, field: str = "settings") -> Mapping[str, Any]:
    """Deep-copy a mapping via validated JSON and wrap the top level read-only."""
    if data is None:
        return MappingProxyType({})
    if not isinstance(data, Mapping):
        raise StorageValidationError("invalid_mapping", f"{field} must be a mapping")
    cloned = json.loads(canonical_json(data, field=field))
    return MappingProxyType(cloned)


def config_digest(settings: Mapping[str, Any]) -> str:
    """Compute a stable SHA-256 hex digest of canonical configuration settings."""
    return hashlib.sha256(canonical_json(settings, field="settings").encode("utf-8")).hexdigest()


@dataclass(frozen=True, kw_only=True)
class RecordMetadata:
    """Versioning and audit timestamps attached to every persisted record."""

    schema_version: str = SCHEMA_VERSION
    storage_schema_version: int = STORAGE_SCHEMA_VERSION
    config_version: str = DEFAULT_CONFIG_VERSION
    created_at: datetime
    updated_at: datetime
    workspace_id: str = "default"

    def __post_init__(self) -> None:
        ensure_nonblank(self.schema_version, "schema_version")
        ensure_nonblank(self.config_version, "config_version")
        ensure_nonblank(self.workspace_id, "workspace_id")
        if type(self.storage_schema_version) is not int or self.storage_schema_version < 1:
            raise ContractError("storage_schema_version", "invalid_value")
        created = ensure_utc(self.created_at, "created_at")
        updated = ensure_utc(self.updated_at, "updated_at")
        if updated < created:
            raise ContractError("updated_at", "before_created_at")
        object.__setattr__(self, "created_at", created)
        object.__setattr__(self, "updated_at", updated)


@dataclass(frozen=True, kw_only=True)
class StoredImport:
    """Persisted import batch report, normalized observations, and version metadata."""

    report: ImportReport
    kind: ImportKind
    events: tuple[Event, ...]
    snapshots: tuple[StockSnapshot, ...]
    source_checksum: str | None = None
    metadata: RecordMetadata


@dataclass(frozen=True, kw_only=True)
class StoredCase:
    """Persisted exception case alongside its storage revision and timestamps."""

    case: ExceptionCase
    version: int
    metadata: RecordMetadata

    def __post_init__(self) -> None:
        if type(self.version) is not int or self.version < 1:
            raise ContractError("version", "invalid_value")


@dataclass(frozen=True, kw_only=True)
class StoredPlan:
    """Persisted shift plan revision and staleness state."""

    plan: Plan
    is_current: bool
    is_stale: bool
    stale_reason: str | None = None
    stale_at: datetime | None = None
    superseded_by_version: int | None = None
    metadata: RecordMetadata

    def __post_init__(self) -> None:
        if type(self.is_current) is not bool or type(self.is_stale) is not bool:
            raise ContractError("is_stale", "invalid_value")
        if self.is_stale:
            ensure_nonblank(self.stale_reason, "stale_reason")
            object.__setattr__(self, "stale_at", ensure_utc(self.stale_at, "stale_at"))
        elif self.stale_reason is not None or self.stale_at is not None or self.superseded_by_version is not None:
            raise ContractError("stale_reason", "unexpected_stale_metadata")


@dataclass(frozen=True, kw_only=True)
class StoredApproval:
    """Persisted supervisor decision bound to an exact non-stale plan revision."""

    approval: Approval
    reason: str | None = None
    metadata: RecordMetadata


@dataclass(frozen=True, kw_only=True)
class StoredOutcome:
    """Persisted execution outcome, verified finding, receipt, and timestamps."""

    outcome: Outcome
    receipt: OutcomeReceipt
    metadata: RecordMetadata


@dataclass(frozen=True, kw_only=True)
class ConfigurationRecord:
    """Versioned controller/scenario configuration persisted with canonical hash."""

    config_version: str
    name: str
    settings: Mapping[str, Any]
    config_hash: str
    synthetic: bool
    estimate_source: str
    is_active: bool
    metadata: RecordMetadata

    def __post_init__(self) -> None:
        ensure_nonblank(self.config_version, "config_version")
        ensure_nonblank(self.name, "name")
        ensure_nonblank(self.config_hash, "config_hash")
        ensure_nonblank(self.estimate_source, "estimate_source")
        if type(self.synthetic) is not bool or type(self.is_active) is not bool:
            raise ContractError("synthetic", "invalid_value")
        frozen = freeze_mapping(self.settings, field="settings")
        if self.config_hash != config_digest(frozen):
            raise ContractError("config_hash", "digest_mismatch")
        object.__setattr__(self, "settings", frozen)


@dataclass(frozen=True, kw_only=True)
class ModelReference:
    """Versioned reference to a risk model artifact and its calibration state."""

    model_version: str
    feature_version: str
    model_family: str
    calibration: CalibrationState
    threshold: float | None = None
    artifact_uri: str | None = None
    artifact_sha256: str | None = None
    synthetic: bool
    details: Mapping[str, Any]
    is_active: bool
    metadata: RecordMetadata

    def __post_init__(self) -> None:
        ensure_nonblank(self.model_version, "model_version")
        ensure_nonblank(self.feature_version, "feature_version")
        ensure_nonblank(self.model_family, "model_family")
        if self.calibration not in ("unchecked", "synthetic_validation", "field_validation"):
            raise ContractError("calibration", "invalid_value")
        if self.threshold is not None:
            if type(self.threshold) not in (int, float) or not math.isfinite(self.threshold) or not 0 <= self.threshold <= 1:
                raise ContractError("threshold", "invalid_value")
            object.__setattr__(self, "threshold", float(self.threshold))
        if self.artifact_uri is not None:
            ensure_nonblank(self.artifact_uri, "artifact_uri")
        if self.artifact_sha256 is not None:
            ensure_nonblank(self.artifact_sha256, "artifact_sha256")
        if type(self.synthetic) is not bool or type(self.is_active) is not bool:
            raise ContractError("synthetic", "invalid_value")
        object.__setattr__(self, "details", freeze_mapping(self.details, field="details"))


@dataclass(frozen=True, kw_only=True)
class StoredRunResult:
    """Persisted simulation evaluation run kept apart from operational tables."""

    run: RunResult
    metadata: RecordMetadata


@dataclass(frozen=True, kw_only=True)
class TransientUIDraft:
    """Explicitly ephemeral UI session state (never stored in StateStore)."""

    screen: str
    batch_draft: str = ""
    selected_case_id: str | None = None
    persisted: Literal[False] = False


@runtime_checkable
class StateStore(Protocol):
    """Backend-agnostic interface for persistent versioned Sentinel state."""

    def storage_schema_version(self) -> int: ...

    def transaction(self) -> AbstractContextManager[None]: ...

    def close(self) -> None: ...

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
    ) -> ConfigurationRecord: ...

    def get_configuration(self, config_version: str) -> ConfigurationRecord | None: ...

    def get_active_configuration(self) -> ConfigurationRecord | None: ...

    def list_configurations(self) -> tuple[ConfigurationRecord, ...]: ...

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
    ) -> ModelReference: ...

    def get_model_reference(self, model_version: str) -> ModelReference | None: ...

    def get_active_model_reference(self) -> ModelReference | None: ...

    def list_model_references(self) -> tuple[ModelReference, ...]: ...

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
    ) -> StoredImport: ...

    def get_import(self, batch_id: str) -> StoredImport | None: ...

    def list_imports(self) -> tuple[StoredImport, ...]: ...

    def list_events(self, *, as_of: datetime | None = None) -> tuple[Event, ...]: ...

    def list_snapshots(self, *, as_of: datetime | None = None) -> tuple[StockSnapshot, ...]: ...

    def load_controller_input(self, as_of: datetime) -> ControllerInput: ...

    def save_cases(
        self,
        cases: Sequence[ExceptionCase],
        *,
        expected_versions: Mapping[str, int] | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> tuple[StoredCase, ...]: ...

    def get_case(self, case_id: str) -> StoredCase | None: ...

    def list_cases(self, *, status: str | None = None) -> tuple[StoredCase, ...]: ...

    def save_plan(
        self,
        plan: Plan,
        *,
        expected_version: int | None = None,
        supersedes_plan_id: str | None = None,
        now: datetime | None = None,
    ) -> StoredPlan: ...

    def get_plan(self, plan_id: str, version: int | None = None) -> StoredPlan | None: ...

    def list_plans(self, *, shift_id: str | None = None, include_stale: bool = True) -> tuple[StoredPlan, ...]: ...

    def mark_plan_stale(
        self,
        plan_id: str,
        *,
        expected_version: int | None = None,
        reason: str,
        now: datetime | None = None,
    ) -> StoredPlan: ...

    def save_approval(
        self,
        approval: Approval,
        *,
        reason: str | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> StoredApproval: ...

    def get_approval(self, approval_id: str) -> StoredApproval | None: ...

    def list_approvals(
        self, *, plan_id: str | None = None, plan_version: int | None = None
    ) -> tuple[StoredApproval, ...]: ...

    def save_outcome(
        self,
        outcome: Outcome,
        *,
        receipt: OutcomeReceipt | None = None,
        config_version: str | None = None,
        now: datetime | None = None,
    ) -> StoredOutcome: ...

    def get_outcome(self, outcome_id: str) -> StoredOutcome | None: ...

    def list_outcomes(self, *, case_id: str | None = None) -> tuple[StoredOutcome, ...]: ...

    def list_verified_findings(self, *, as_of: datetime | None = None) -> tuple[VerifiedFinding, ...]: ...

    def save_experiment_run(self, run: RunResult, *, now: datetime | None = None) -> StoredRunResult: ...

    def get_experiment_run(self, run_id: str) -> StoredRunResult | None: ...

    def list_experiment_runs(
        self, *, policy: str | None = None, scenario_version: str | None = None
    ) -> tuple[StoredRunResult, ...]: ...

    def reset_operational_state(self) -> None: ...
