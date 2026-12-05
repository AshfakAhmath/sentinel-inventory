# SNT-007 persistent storage and versioned state

This document describes the replaceable storage contract (`StateStore`) in
[`sentinel/storage.py`](../sentinel/storage.py) and its local SQLite backend
(`SQLiteStateStore`) in [`sentinel/sqlite_store.py`](../sentinel/sqlite_store.py).

## Persisted domains vs temporary UI state

`StateStore` persists eight application domains using stable IDs, UTC-normalized
timestamps, schema/configuration versions, and `BEGIN IMMEDIATE` / `SAVEPOINT`
transactions:

| Domain | Records persisted | Key invariants |
| --- | --- | --- |
| Imports | `ImportReport` (`input_version != None`), `ValidationIssue`, `Event`, `StockSnapshot` | Idempotent replay; conflicting ID reuse rolls back batch; negative recorded stock preserved; original provenance retained |
| Cases | `ExceptionCase`, `Evidence`, `RiskEstimate` | Positive integer case revision; optional optimistic `expected_versions` check |
| Plans | `Plan`, `ActionOption`, `RepairTicket` | `(plan_id, version)` history with `plan_heads`; rejects writes to stale/superseded versions and optimistic `expected_version` conflicts |
| Approvals | `Approval` + optional reason | Bound to exact non-stale `(plan_id, plan_version, action_id)`; rejects stale plans and duplicate action decisions |
| Outcomes | `Outcome`, `VerifiedFinding`, `OutcomeReceipt` | Requires persisted `"approve"` `Approval` and `ExceptionCase`; enforces one completion per `approval_id`; computes/stores released minutes |
| Configurations | `ConfigurationRecord` | Canonical JSON + SHA-256 `config_hash`; activating a new version marks mismatched open plans stale |
| Model references | `ModelReference` | Tracks `model_version`, `feature_version`, `calibration`, `threshold`, `artifact_uri`, `synthetic` |
| Experiment runs | `RunResult`, `MetricComponent` | Stored separately from operational tables; preserved across `reset_operational_state()` |

Temporary UI state (for example Streamlit `st.session_state["batch_draft"]`,
active workspace navigation, table filters, and unconfirmed import previews with
`input_version=None`) is represented explicitly as ephemeral (`TransientUIDraft`)
and is rejected or excluded from `StateStore`.

## Schema versioning and timestamps

- Every stored wrapper carries `RecordMetadata`: `schema_version` (`"snt-004.draft1"`),
  `storage_schema_version` (`1`), `config_version`, UTC `created_at`, UTC
  `updated_at`, and `workspace_id`.
- SQLite tracks applied migrations in `schema_migrations` and `PRAGMA user_version`.
  Opening a database created by a newer incompatible schema version raises
  `StorageVersionError`.
- All timestamps must be timezone-aware (`ContractError` otherwise) and are
  normalized and stored in UTC with fixed microsecond formatting for exact
  chronological range queries.

## Operational isolation and hosting replacement

- `load_controller_input(as_of)` returns only observed `Event`, `StockSnapshot`,
  and outcome-backed `VerifiedFinding` records with timestamps `<= as_of`.
  It never reads simulator truth, pre-shift ticket fixtures, or `experiment_runs`.
- `SQLiteStateStore` resolves `SENTINEL_DB_PATH` (defaulting to
  `data/local/sentinel.sqlite3`, matching `.env.example`) and supports
  `workspace_id` scoping so separate demo sessions can isolate and reset
  operational state without deleting saved benchmark runs.
- Hosting providers with ephemeral local filesystems cannot rely on local SQLite
  files surviving redeploys; SNT-009 can supply a Postgres or managed-database
  implementation of `StateStore` without modifying application services.
