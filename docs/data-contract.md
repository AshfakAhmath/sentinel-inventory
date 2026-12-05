# SNT-004 shared Python contract

**Review candidate, draft 1.** The merged [architecture](architecture.md) still records its team walkthrough as pending. This local implementation is available for review. Record the architecture decision and obtain affected teammates' review before a dependent change merges. The designated SNT-004 reviewer is @AshfakAhmath.

[Record definitions](../sentinel/schemas.py) give the exact keyword names, types, enum values and defaults. [Application interfaces](../sentinel/interfaces.py) give the synchronous Python signatures. These ports have no runtime service implementation yet. [Executable synthetic examples](../tests/test_contract.py) exercise the record constructors.

## Conventions

Every record carries schema_version `snt-004.draft1`. IDs and version references are nonblank opaque strings, except for the positive integer plan revision. Importers preserve source identities across retries and namespace observation IDs across sources and record kinds. Approval binds the plan ID, revision and action ID. Storage must reject conflicting reuse of an ID and return the original receipt for an identical replay.

All instants are timezone-aware and denote absolute time. Normalize to UTC for storage. effective_at denotes occurrence or snapshot time, available_at the first time the observation could be used, and verified_at the first time a verified finding became available. Deadline fields can refer to the future. Input history contains only verified findings supplied by the outcome service. Simulator physical balances, fault IDs, audited targets and benchmark components have no operational input fields. Import adapters must allowlist columns, validate provenance and reject unexpected fields before constructing records. Free text and source identifiers must never be used to smuggle simulator labels into features.

Event quantity and recorded_quantity use the explicit source unit. Negative recorded stock remains observable. Unknown quantities and identifiers use None. Unknown conversions stay unresolved. missing_fields names missing case attributes. An unavailable probability requires a reason and differs from numeric zero. A model estimate carries a feature version, model version and calibration state. Critical escalation operates independently of estimate availability.

planned_minutes is estimated direct labour. For Verify, follow_up_minutes is the longest eligible follow-up branch. reserved_minutes covers both. expected_loss_reduction is a signed expected amount in LKR over eight hours. Disruption and ticket costs are LKR. estimate_source identifies the assumption set or measurement basis. Synthetic input carries synthetic=True. Estimates are prospective even when based on measured durations. actual_minutes is elapsed labour recorded after execution, including travel and repeated work. Benchmark runtime is measured in seconds and raw components declare individual units.

## Operation responsibilities

| Port | Caller and required behaviour |
| --- | --- |
| import_records | Preview reports row-level issues and duplicates without writing. Confirm persists valid normalized observations idempotently. input_version identifies the committed input, or None for preview or rejection. |
| build_cases | Uses observations and verified history through as_of. Group correlated sources, retain missing provenance, preserve critical bypass and review deadlines. Update recurrence once per verified outcome. |
| plan_shift | available_minutes is net of existing commitments. Reserve mandatory work and the common 10% audit allowance first. The plan records audit capacity separately from selected case actions. Report uncovered mandatory IDs and missing minutes. Each selected case has one action including explicit Defer. Charge each linked repair ticket once. |
| approve_action | Supervisor approves or rejects an exact revision. Check current revision, lifecycle, capacity and prerequisites transactionally. Return a validation issue for stale or ineligible requests. Critical status never grants execution approval. |
| record_outcome | Match stored approval and action, record actual work once, release unused reservation and flag replanning. A failed or unresolved attempt can consume labour. A follow-up requires fresh approval. |
| run_benchmark | Evaluation-only entry point. Resolve versioned scenario/configuration and model, use ordinary observed policy inputs, and return synthetic metrics or an explicit failure/incomplete reason. |

ContractError exposes field and code for invalid record values. ImportReport supplies per-row issues, and command failures use ValidationIssue. Row numbers are one-based data rows excluding the header. Python rejects unexpected constructor keywords. Operational services own authorization, referential integrity, input normalization, idempotency and persistent transition checks.

Codex assisted with the local proposal and synthetic contract tests. No team review, fitted model, controller performance or warehouse measurements are claimed.
