# Sentinel 2.0: exact AI task prompts

Use this with [PROJECT_GUIDE.md](../PROJECT_GUIDE.md). Choose one task and copy
only its fenced prompt into the coding agent. Give the agent access to the real
repository and the live GitHub issue. The prompt tells it to inspect current
work before editing; a dependency in this catalogue is not proof of completion.

The prompts are an implementation handoff, not evidence of completed work. Current
issue assignment and reviewed contracts take precedence over this initial snapshot.
All task scope and acceptance checks below are carried from the created backlog.
Planning estimates, initial assignments and pending invitations are deliberately
not embedded as permanent instructions.

Default: the member reviews and performs commits/pushes/PRs. If you want the agent
to perform an additional remote action, state that in your own instruction. An
agent should report a blocked dependency or missing access precisely rather than
claiming it read an issue, ran a test or deployed a system it could not access.

## Quick index

- [SNT-001: Set up the shared repository and contribution workflow](#snt-001)
- [SNT-002: Create a reproducible local development environment](#snt-002)
- [SNT-003: Agree on architecture, screens and application boundaries](#snt-003)
- [SNT-004: Define shared records and application interfaces](#snt-004)
- [SNT-005: Create the five-case arithmetic fixture and expected outputs](#snt-005)
- [SNT-006: Build the application shell and navigation](#snt-006)
- [SNT-007: Implement persistent storage and versioned state](#snt-007)
- [SNT-008: Add automated checks for shared changes](#snt-008)
- [SNT-009: Prove deployment and storage early](#snt-009)
- [SNT-010: Define CSV templates and import examples](#snt-010)
- [SNT-011: Implement import validation and data-quality reports](#snt-011)
- [SNT-012: Normalize records and prevent duplicate import effects](#snt-012)
- [SNT-013: Connect the import screen to real validation and storage](#snt-013)
- [SNT-014: Build observable exception cases and their lifecycle](#snt-014)
- [SNT-015: Build the exception list and detail workspace](#snt-015)
- [SNT-016: Implement seeded warehouse state and movement generation](#snt-016)
- [SNT-017: Generate inventory faults and normal/stress scenarios](#snt-017)
- [SNT-018: Implement critical-response rules and urgency](#snt-018)
- [SNT-019: Implement provenance grouping and corroboration](#snt-019)
- [SNT-020: Implement signal decay and verified recurrence memory](#snt-020)
- [SNT-021: Build the observed feature and audited-label pipeline](#snt-021)
- [SNT-022: Train and save the regularized risk model](#snt-022)
- [SNT-023: Validate calibration and freeze thresholds](#snt-023)
- [SNT-024: Implement consequence and action utility calculations](#snt-024)
- [SNT-025: Implement action eligibility and prerequisites](#snt-025)
- [SNT-026: Implement verification value and follow-up reservation](#snt-026)
- [SNT-027: Implement shared process-repair tickets](#snt-027)
- [SNT-028: Implement the shift labour ledger and mandatory reserves](#snt-028)
- [SNT-029: Implement constrained multi-action optimization](#snt-029)
- [SNT-030: Implement safe planner fallback and failure reporting](#snt-030)
- [SNT-031: Verify the worked example and planner invariants](#snt-031)
- [SNT-032: Connect the shift-planning screen to the real controller](#snt-032)
- [SNT-033: Build recommendation evidence cards and explanations](#snt-033)
- [SNT-034: Implement approval, rejection and plan version checks](#snt-034)
- [SNT-035: Implement verified outcome recording and action effects](#snt-035)
- [SNT-036: Close the feedback loop and replan after outcomes](#snt-036)
- [SNT-037: Build the operational overview and case-history views](#snt-037)
- [SNT-038: Implement configuration, reset and export controls](#snt-038)
- [SNT-039: Audit hidden-truth, timing and UI data boundaries](#snt-039)
- [SNT-040: Implement fair baseline policies](#snt-040)
- [SNT-041: Build the paired simulation experiment runner](#snt-041)
- [SNT-042: Implement and verify the four KPI calculations](#snt-042)
- [SNT-043: Run normal and stress experiments with sensitivity checks](#snt-043)
- [SNT-044: Run immune-mechanism ablation experiments](#snt-044)
- [SNT-045: Summarize results, uncertainty and limitations](#snt-045)
- [SNT-046: Build the evaluation screen and evidence export](#snt-046)
- [SNT-047: Test the complete user workflow and regression cases](#snt-047)
- [SNT-048: Review demo privacy, access and session isolation](#snt-048)
- [SNT-049: Deploy the integrated MVP and verify evaluator access](#snt-049)
- [SNT-050: Record additional validation and implementation evidence](#snt-050)
- [SNT-051: Prepare architecture and nature-lens defence material](#snt-051)
- [SNT-052: Write the five-page Round 2 technical report](#snt-052)
- [SNT-053: Record the narrated demonstration video](#snt-053)
- [SNT-054: Package the release, README and disclosures](#snt-054)
- [SNT-055: Perform independent final review and explanation rehearsal](#snt-055)
- [SNT-056: Assemble and submit the Round 2 deliverables](#snt-056)

## Copyable prompts

<a id="snt-001"></a>

### SNT-001: Set up the shared repository and contribution workflow

```text
Implement SNT-001: Set up the shared repository and contribution workflow in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/1
Dependencies: None

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
README.md, CONTRIBUTING.md, .github/pull_request_template.md and foundation folders.

Required scope:
- Create the repository structure, README, Python ignore rules and task board.
- Define one implementer and a different reviewer per issue; rotate people between areas.
- Add a pull-request template with task code, changed behaviour and verification evidence.

Acceptance criteria to demonstrate:
- All three members can clone the repository and make a small reviewed contribution.
- Task codes remain independent of GitHub issue numbers.
- No member is assigned permanently to UI, algorithms or data.

Task-specific note: inspect the existing SNT-001 scaffold and merged setup PR before changing it. Preserve the project guide and existing contribution documents. Keep issue #1 open if the team-access/contribution or board checks remain unverified.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-002"></a>

### SNT-002: Create a reproducible local development environment

```text
Implement SNT-002: Create a reproducible local development environment in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/2
Dependencies: SNT-001 (GitHub #1)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
environment/dependency files, README setup instructions and development documentation.

Required scope:
- Choose and document one supported Python version and compatible package versions.
- Keep the approved Python/Streamlit approach unless the team records a justified architecture change.
- Add one documented application launch command and test command.

Acceptance criteria to demonstrate:
- A clean environment installs the declared dependencies and launches successfully.
- All three members run the same environment configuration.
- Secrets and local environments are excluded from version control.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-003"></a>

### SNT-003: Agree on architecture, screens and application boundaries

```text
Implement SNT-003: Agree on architecture, screens and application boundaries in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/3
Dependencies: SNT-001 (GitHub #1)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
docs/architecture.md and approved-architecture notes in PROJECT_GUIDE.md.

Required scope:
- Draw the observed-data, controller, planner, application, simulator and evaluator boundaries.
- Define the full import-to-outcome journey and the planned application screens.
- Record the single-active-lot/assigned-bin prototype scope and explain deferred warehouse integrations.

Acceptance criteria to demonstrate:
- The diagram identifies where hidden simulator truth is stored and who can read it.
- Each screen has a named application operation and expected response.
- Everyone can explain the same workflow and the limits of the MVP.

Publish the reviewed architecture/contract decisions in the target documents and update PROJECT_GUIDE.md when a baseline changes. Do not claim an unreviewed proposal is already an approved shared contract.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-004"></a>

### SNT-004: Define shared records and application interfaces

```text
Implement SNT-004: Define shared records and application interfaces in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/4
Dependencies: SNT-002 (GitHub #2), SNT-003 (GitHub #3)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
sentinel/schemas.py, docs/data-contract.md and shared interface checks.

Required scope:
- Define typed Event, StockSnapshot, ExceptionCase, Evidence, RiskEstimate, ActionOption, RepairTicket, Plan, Outcome and RunResult records.
- Specify IDs, units, timestamps, schema version, provenance, missingness and assumed-versus-measured fields.
- Define interfaces such as import_records, build_cases, plan_shift, approve_action, record_outcome and run_benchmark; these need not be HTTP endpoints.

Acceptance criteria to demonstrate:
- Example input/output records validate against the agreed definitions.
- Controller input types exclude hidden truth and future outcomes.
- Validation errors and unavailable estimates have explicit representations.
- The team reviews shared interface changes before dependent work merges.

Publish the reviewed architecture/contract decisions in the target documents and update PROJECT_GUIDE.md when a baseline changes. Do not claim an unreviewed proposal is already an approved shared contract.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-005"></a>

### SNT-005: Create the five-case arithmetic fixture and expected outputs

```text
Implement SNT-005: Create the five-case arithmetic fixture and expected outputs in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/5
Dependencies: SNT-004 (GitHub #4)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
data/examples/ worked-shift fixture and independent expected-output checks.

Required scope:
- Encode proposal cases A-E and the 50-minute worked shift as labelled assumptions.
- Store expected mandatory work, audit reserve, permitted actions and utilities separately from planner implementation.
- Document why this fixture permits only the shown actions plus Defer.

Acceptance criteria to demonstrate:
- The expected optimum is B+C: utility 118, 32 discretionary minutes and 43/50 total minutes.
- Greedy B+D gives 96 and B+C+D cannot fit in 39 discretionary minutes.
- The fixture is never labelled an experimental performance result.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-006"></a>

### SNT-006: Build the application shell and navigation

```text
Implement SNT-006: Build the application shell and navigation in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/6
Dependencies: SNT-002 (GitHub #2), SNT-003 (GitHub #3), SNT-004 (GitHub #4)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
app.py and the approved UI/application-service boundaries.

Required scope:
- Create navigation for overview, imports, exceptions, shift planner, outcomes and evaluation.
- Use a replaceable application-service boundary so sample responses can later be replaced with real operations.
- Include clear empty, loading, validation-error and unavailable-model states.

Acceptance criteria to demonstrate:
- All screens open using the documented launch command.
- Temporary example responses are visibly labelled.
- Changing screens does not silently erase in-progress form values.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-007"></a>

### SNT-007: Implement persistent storage and versioned state

```text
Implement SNT-007: Implement persistent storage and versioned state in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/7
Dependencies: SNT-004 (GitHub #4)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
storage services, schema versioning and transaction checks.

Required scope:
- Create versioned storage for imports, cases, plans, approvals, outcomes, configurations, model references and experiment runs.
- Use transactions and stable IDs; distinguish persisted application records from temporary UI state.
- Define the storage interface so local SQLite can be replaced if hosting requires different persistence.

Acceptance criteria to demonstrate:
- A restart preserves saved cases and outcomes.
- Failed writes do not leave partially applied updates.
- Stored records include their schema/configuration version and timestamps.
- Two writes to a stale plan cannot silently overwrite a newer version.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-008"></a>

### SNT-008: Add automated checks for shared changes

```text
Implement SNT-008: Add automated checks for shared changes in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/8
Dependencies: SNT-001 (GitHub #1), SNT-002 (GitHub #2), SNT-004 (GitHub #4)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
.github/workflows/ and documented local verification commands.

Required scope:
- Configure a lightweight automated test job for pull requests and shared main changes.
- Run syntax/import checks and meaningful tests as they are introduced.
- Document the review rule and configure branch protection if the repository plan supports it.

Acceptance criteria to demonstrate:
- An intentionally failing check is visible before merge.
- A clean change passes the same commands locally and remotely.
- The workflow contains no hard-coded secrets.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-009"></a>

### SNT-009: Prove deployment and storage early

```text
Implement SNT-009: Prove deployment and storage early in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/9
Dependencies: SNT-006 (GitHub #6), SNT-007 (GitHub #7)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
deployment configuration and documented persistence/session-isolation evidence.

Required scope:
- Select a browser-hosting approach compatible with the application and dependency needs.
- Deploy the shell and verify what survives a restart/redeploy; provide persistent storage where required.
- Decide how separate demo sessions are isolated and how a reviewer can reset their own synthetic session.

Acceptance criteria to demonstrate:
- Another member opens the application from its link on a different device.
- A documented persistence check passes on the chosen host.
- One reviewer cannot delete another session or alter the saved benchmark evidence.
- Record any hosting limits before building further assumptions around the host.

For remote hosting/submission actions, follow the current user's authorization and available access. Prepare and verify the concrete artifact/link first. Do not claim publication, working access or submission without observing the outcome.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-010"></a>

### SNT-010: Define CSV templates and import examples

```text
Implement SNT-010: Define CSV templates and import examples in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/10
Dependencies: SNT-004 (GitHub #4)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
data/examples/ CSV templates and input-format documentation.

Required scope:
- Provide stock snapshot, movement event and verified-count templates.
- Include valid small samples plus invalid examples for missing keys, wrong units and duplicate IDs.
- Document required and optional fields and the treatment of timestamps.

Acceptance criteria to demonstrate:
- Templates match shared schemas and the proposal fields.
- Every synthetic sample is labelled.
- A teammate can create a valid import without reading implementation code.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-011"></a>

### SNT-011: Implement import validation and data-quality reports

```text
Implement SNT-011: Implement import validation and data-quality reports in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/11
Dependencies: SNT-010 (GitHub #10)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
ingestion validation and row-level data-quality responses.

Required scope:
- Parse supported files with bounded size and clear row-level errors.
- Check types, IDs, required columns, quantities and timestamps; distinguish optional missingness from invalid records.
- Return a preview and an explicit accepted/rejected-record summary.

Acceptance criteria to demonstrate:
- Bad keys block affected physical-action candidates.
- Missing optional fields remain missingness indicators rather than invented facts.
- Malformed files produce useful errors without crashing the application.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-012"></a>

### SNT-012: Normalize records and prevent duplicate import effects

```text
Implement SNT-012: Normalize records and prevent duplicate import effects in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/12
Dependencies: SNT-007 (GitHub #7), SNT-011 (GitHub #11)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
normalization, import storage and idempotency checks.

Required scope:
- Normalize units and timestamps using documented conversion rules.
- Deduplicate by stable event IDs and preserve the original provenance.
- Persist accepted imports and their quality summaries transactionally.

Acceptance criteria to demonstrate:
- Importing the same file twice does not apply its movements twice.
- Unknown conversions are flagged rather than guessed.
- Equivalent valid records produce consistent normalized values.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-013"></a>

### SNT-013: Connect the import screen to real validation and storage

```text
Implement SNT-013: Connect the import screen to real validation and storage in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/13
Dependencies: SNT-006 (GitHub #6), SNT-012 (GitHub #12)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
import UI wired to existing ingestion/storage services.

Required scope:
- Wire upload, preview, validation report and import confirmation to application services.
- Show imported record counts, source, age and completeness.
- Allow users to inspect rejected rows and correct a file before importing.

Acceptance criteria to demonstrate:
- Valid records remain after restart.
- Rejected rows and missing optional fields are visible.
- The application distinguishes sample-data mode from uploaded-data mode.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-014"></a>

### SNT-014: Build observable exception cases and their lifecycle

```text
Implement SNT-014: Build observable exception cases and their lifecycle in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/14
Dependencies: SNT-004 (GitHub #4), SNT-012 (GitHub #12)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
case-building services, case identity and lifecycle validation.

Required scope:
- Create cases from supported observable stock and movement inconsistencies and event triggers.
- Define lifecycle transitions, evidence attachments, reopening, deferral reasons and review deadlines.
- Keep case identity stable and do not create exceptions from hidden physical mismatches.

Acceptance criteria to demonstrate:
- Repeated processing does not create duplicate active cases for the same documented concern.
- Illegal status changes are rejected.
- An undetected hidden error does not become visible merely because the simulator knows it exists.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-015"></a>

### SNT-015: Build the exception list and detail workspace

```text
Implement SNT-015: Build the exception list and detail workspace in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/15
Dependencies: SNT-006 (GitHub #6), SNT-014 (GitHub #14)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
exception list/detail UI and evidence/history service calls.

Required scope:
- Display searchable/filterable cases with urgency, status, provenance and data-quality warnings.
- Show an evidence timeline and history of decisions without requiring a risk model to exist yet.
- Provide clearly labelled unavailable values instead of placeholder confidence scores.

Acceptance criteria to demonstrate:
- Selecting a case displays its actual stored evidence and lifecycle.
- Filters do not change underlying records.
- No simulator-truth fields appear in operational views.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-016"></a>

### SNT-016: Implement seeded warehouse state and movement generation

```text
Implement SNT-016: Implement seeded warehouse state and movement generation in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/16
Dependencies: SNT-004 (GitHub #4), SNT-010 (GitHub #10)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
simulator state, seeded movement generator and smoke/benchmark configuration.

Required scope:
- Generate the proposal warehouse configuration: 4,000 SKUs, 1,200 locations, zones, shifts and 90 simulated days.
- Maintain separate recorded WMS and physical states with ABC demand, movements and product-risk attributes.
- Make seeds and all A1-A5 parameters explicit; retain a smaller smoke configuration.

Acceptance criteria to demonstrate:
- The same seed/configuration reproduces the same exogenous inputs.
- Stock accounting conserves units apart from explicitly recorded receipts, shipments and losses.
- Generated observed exports conform to the import schemas.
- Controllers receive only the observed projection.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-017"></a>

### SNT-017: Generate inventory faults and normal/stress scenarios

```text
Implement SNT-017: Generate inventory faults and normal/stress scenarios in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/17
Dependencies: SNT-016 (GitHub #16)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
simulator fault generator and normal/stress configurations.

Required scope:
- Add missed updates, misplacement, scan failures, delayed synchronization and configurable common-device faults.
- Support nominal, peak/half-labour and missing-data/correlated-fault configurations from the proposal.
- Store causal truth privately for evaluation, with declared rates and action-effect assumptions.

Acceptance criteria to demonstrate:
- Fault injections change physical/recorded states in the documented way.
- Scenario configuration changes the generated behaviour.
- Common-device failures can produce several correlated alerts without being independent errors.
- All data and parameters are labelled synthetic/assumed.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-018"></a>

### SNT-018: Implement critical-response rules and urgency

```text
Implement SNT-018: Implement critical-response rules and urgency in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/18
Dependencies: SNT-014 (GitHub #14)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
critical rules, urgency/deadline handling and overload-facing responses.

Required scope:
- Implement validated negative stock, active-bin expiry, temperature and repeated-short-pick triggers.
- Bypass soft corroboration for critical investigation; require confirmation before relocation.
- Represent single-source high-consequence verification deadlines and increasing unresolved urgency.

Acceptance criteria to demonstrate:
- A critical case is not suppressed by cooldown, missing corroboration or a low risk score.
- Urgent mismatch creates verification rather than an unconfirmed move.
- Missing capacity is surfaced as overload instead of silently dropping mandatory work.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-019"></a>

### SNT-019: Implement provenance grouping and corroboration

```text
Implement SNT-019: Implement provenance grouping and corroboration in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/19
Dependencies: SNT-014 (GitHub #14)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
provenance grouping, corroboration rules and eligibility evidence.

Required scope:
- Group device/process, location and inventory-state evidence.
- Collapse common event, source, transaction and device provenance conservatively.
- Require the declared probability threshold and two provenance groups for ordinary costly counting, with critical/deadline rules preserved.

Acceptance criteria to demonstrate:
- Five failures from the same scanner do not count as five independent sources.
- Missing source IDs weaken evidence support.
- Thresholds are configurable and later selected on validation data.
- Cases failing the soft gate receive a reason and review path.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-020"></a>

### SNT-020: Implement signal decay and verified recurrence memory

```text
Implement SNT-020: Implement signal decay and verified recurrence memory in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/20
Dependencies: SNT-007 (GitHub #7), SNT-019 (GitHub #19)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
signal decay, verified recurrence storage and idempotent memory updates.

Required scope:
- Implement strongest decayed signal per group and time-decayed recurrence features.
- Use the declared signal/memory half-lives and bounded memory features.
- Update recurrence only from verified outcomes and store the provenance of updates.

Acceptance criteria to demonstrate:
- An empty evidence group scores zero.
- A half-life test halves an isolated signal or prior memory contribution.
- Unverified alerts do not reinforce memory.
- Memory cannot suppress a critical trigger.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-021"></a>

### SNT-021: Build the observed feature and audited-label pipeline

```text
Implement SNT-021: Build the observed feature and audited-label pipeline in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/21
Dependencies: SNT-017 (GitHub #17), SNT-020 (GitHub #20)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
observed features, controlled audit-label exports and development splits.

Required scope:
- Produce feature records from available observations, including signal groups, memory, missingness and count age.
- Collect verified development/audit labels through a controlled evaluator-to-training export.
- Split by the declared development days/seeds and forbid future values, fault IDs and current hidden truth as features.

Acceptance criteria to demonstrate:
- Feature extraction works with missing optional fields.
- Training examples carry label timing and source.
- A check rejects forbidden feature columns and future-label leakage.
- Random-audit sampling is represented so selective feedback can be inspected.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-022"></a>

### SNT-022: Train and save the regularized risk model

```text
Implement SNT-022: Train and save the regularized risk model in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/22
Dependencies: SNT-021 (GitHub #21)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
risk-model training, saved preprocessing/model metadata and prediction service.

Required scope:
- Train the proposed logistic regression on the development partition.
- Save the fitted preprocessing, coefficients, feature order, training configuration and model version.
- Expose a prediction service shared by planner and interface.

Acceptance criteria to demonstrate:
- A saved model reload produces the same predictions on a fixture.
- Probabilities lie in [0,1] and use observed features only.
- Missing/unusable model artifacts yield an explicit unavailable or uncalibrated state.
- No assumed fixture probability is presented as a trained result.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-023"></a>

### SNT-023: Validate calibration and freeze thresholds

```text
Implement SNT-023: Validate calibration and freeze thresholds in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/23
Dependencies: SNT-022 (GitHub #22)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
validation diagnostics, threshold selection and frozen model/configuration metadata.

Required scope:
- Use the declared validation partition to inspect calibration and select soft-gate thresholds.
- Record discrimination/calibration diagnostics appropriate to sample size and label coverage.
- Freeze model/threshold configuration before independent test seeds.

Acceptance criteria to demonstrate:
- Test data is not used for tuning.
- Insufficient label support is disclosed and scores remain marked uncalibrated where appropriate.
- The application can show model and threshold versions.
- Optional uncertainty ranges are labelled sensitivity estimates, not guaranteed confidence.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-024"></a>

### SNT-024: Implement consequence and action utility calculations

```text
Implement SNT-024: Implement consequence and action utility calculations in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/24
Dependencies: SNT-004 (GitHub #4), SNT-018 (GitHub #18)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
consequence/loss model and action utility calculation traces.

Required scope:
- Implement the common eight-hour horizon, LKR loss assumptions and mutually exclusive loss outcomes.
- Calculate expected untreated-versus-action loss reduction, labour and disruption costs with Defer utility zero.
- Separate record-error and device/process-fault probabilities; expose uncertain inputs and action-effect assumptions.

Acceptance criteria to demonstrate:
- Probability is not multiplied twice.
- Utility components have consistent units and sum correctly.
- No overlapping stockout/expiry loss is counted twice.
- Assumed costs and action effects are visible in the calculation trace.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-025"></a>

### SNT-025: Implement action eligibility and prerequisites

```text
Implement SNT-025: Implement action eligibility and prerequisites in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/25
Dependencies: SNT-018 (GitHub #18), SNT-019 (GitHub #19), SNT-024 (GitHub #24)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
candidate-action builder and service-level eligibility/prerequisite checks.

Required scope:
- Create candidates for Verify, Count, Relocate, Defer and Process Repair.
- Enforce confirmed source, destination, quantity and handling checks for relocation; enforce skill/zone constraints.
- Attach reasons for ineligible actions and review deadlines to deferred cases.

Acceptance criteria to demonstrate:
- An unconfirmed move is blocked in the service layer as well as the UI.
- Critical investigation remains available even without a calibrated model.
- Defer preserves a reason/deadline and is not equivalent to closing a case.
- Unsupported actions cannot be injected by editing a UI field.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-026"></a>

### SNT-026: Implement verification value and follow-up reservation

```text
Implement SNT-026: Implement verification value and follow-up reservation in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/26
Dependencies: SNT-024 (GitHub #24), SNT-025 (GitHub #25)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
verification outcome model, one-step information value and reservation ledger.

Required scope:
- Implement the proposal one-step expected follow-up decision over possible verification results.
- Reserve Verify duration plus the longest eligible follow-up branch within the same horizon.
- Release unused time after the observed outcome; do not claim same-shift information benefit from late results.

Acceptance criteria to demonstrate:
- Verify is not assigned zero benefit merely because it does not change stock.
- The longest follow-up branch fits the reservation used by the planner.
- An observed result changes eligible follow-up work and the remaining budget.
- No follow-up benefit or labour cost is counted twice.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-027"></a>

### SNT-027: Implement shared process-repair tickets

```text
Implement SNT-027: Implement shared process-repair tickets in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/27
Dependencies: SNT-024 (GitHub #24), SNT-025 (GitHub #25)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
shared repair-ticket construction and unique cost/benefit accounting.

Required scope:
- Link affected cases to a shared repair ticket using observed evidence.
- Charge ticket duration/disruption once while assigning each distinct case its own benefit once.
- Retain the proposal limit of at most one repair group per case.

Acceptance criteria to demonstrate:
- Several scanner-related cases create one eligible repair job.
- Selecting several linked cases does not multiply repair cost or duplicate a benefit.
- A repair result is not automatically treated as proof that every inventory record is correct.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-028"></a>

### SNT-028: Implement the shift labour ledger and mandatory reserves

```text
Implement SNT-028: Implement the shift labour ledger and mandatory reserves in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/28
Dependencies: SNT-018 (GitHub #18), SNT-025 (GitHub #25)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
shift labour ledger, mandatory reserves, actual minutes and overload checks.

Required scope:
- Track total capacity, critical work, the common random-audit reserve, planned reservations and actual minutes.
- Document the 10% audit rule and whole-action rounding used in the toy fixture.
- Expose remaining capacity, skill/zone eligibility and mandatory overload.

Acceptance criteria to demonstrate:
- All audits, verification, travel, repair and repeated work consume their declared minutes.
- Capacity cannot be spent twice across plans or completed tasks.
- An impossible mandatory workload produces a visible shortfall.
- The five-case fixture leaves 39 discretionary minutes.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-029"></a>

### SNT-029: Implement constrained multi-action optimization

```text
Implement SNT-029: Implement constrained multi-action optimization in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/29
Dependencies: SNT-026 (GitHub #26), SNT-027 (GitHub #27), SNT-028 (GitHub #28)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
MILP formulation, solver interface and independent feasibility verification.

Required scope:
- Build the MILP with one selected action per case including Defer, shared repair variables, prerequisites and available labour.
- Maximize the consistent utility objective using the agreed common horizon.
- Return a plan, reservations, objective components, solver status and timing.

Acceptance criteria to demonstrate:
- Every selected action is eligible and total reserved time fits capacity.
- Shared repair cost is charged once.
- A small exhaustive enumeration agrees with the solver on known fixtures.
- The planner reports infeasibility rather than fabricating a valid schedule.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-030"></a>

### SNT-030: Implement safe planner fallback and failure reporting

```text
Implement SNT-030: Implement safe planner fallback and failure reporting in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/30
Dependencies: SNT-029 (GitHub #29)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
solver timeout/failure handling, feasible greedy fallback and diagnostic output.

Required scope:
- Handle time limits, unavailable solver, invalid inputs and failed solutions.
- Use a feasible greedy fallback with the same prerequisites, critical rules and budget ledger.
- Log an incumbent/bound/gap where available and do not claim unavailable optimality evidence.

Acceptance criteria to demonstrate:
- Forced timeout yields a feasible labelled fallback or a clear failure state.
- No incomplete solver vector is treated as an approved plan.
- Mandatory overload remains visible in fallback mode.
- UI/service callers receive structured failure reasons.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-031"></a>

### SNT-031: Verify the worked example and planner invariants

```text
Implement SNT-031: Verify the worked example and planner invariants in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/31
Dependencies: SNT-005 (GitHub #5), SNT-030 (GitHub #30)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
independent worked-example enumeration and planner invariant checks.

Required scope:
- Run the real planner on the fixed A-E fixture and enumerate permitted combinations independently.
- Cover budget boundaries, shared repair, unavailable relocation and verification reservations.
- Store readable test evidence for team review.

Acceptance criteria to demonstrate:
- The real planner returns B+C with utility 118 and 43/50 total minutes on the declared fixture.
- The check detects deliberately duplicated repair charges.
- Budget changes cause valid recalculation rather than fixed queue output.
- The report labels this an arithmetic check, not empirical benefit.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-032"></a>

### SNT-032: Connect the shift-planning screen to the real controller

```text
Implement SNT-032: Connect the shift-planning screen to the real controller in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/32
Dependencies: SNT-015 (GitHub #15), SNT-023 (GitHub #23), SNT-030 (GitHub #30)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
shift-planning UI wired to the real controller and versioned plan storage.

Required scope:
- Wire selected observed cases, configuration and labour budget to the real controller/planner.
- Display selected/deferred actions, reserved time, critical work, audit allowance and solver status.
- Store plan versions with data/model/configuration references.

Acceptance criteria to demonstrate:
- Changing input or budget recalculates the plan.
- The screen distinguishes assumed, uncalibrated and fitted estimates.
- An old plan is marked stale when its relevant inputs change.
- No fixture-only queue remains behind a live planning button.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-033"></a>

### SNT-033: Build recommendation evidence cards and explanations

```text
Implement SNT-033: Build recommendation evidence cards and explanations in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/33
Dependencies: SNT-020 (GitHub #20), SNT-024 (GitHub #24), SNT-032 (GitHub #32)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
recommendation cards using real evidence and calculation traces.

Required scope:
- Show sources, grouped evidence, urgency, missingness, risk estimate and action prerequisites.
- Explain gross expected loss reduction, labour/disruption cost, reservations and why alternatives wait.
- Show shared repair links and the limits of uncertain estimates in plain language.

Acceptance criteria to demonstrate:
- Displayed components reconcile with the planner calculation trace.
- A deferred case has a specific reason and deadline.
- Critical bypass and fallback plans are clearly labelled.
- Operational views do not display ground-truth accuracy as a live measurement.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-034"></a>

### SNT-034: Implement approval, rejection and plan version checks

```text
Implement SNT-034: Implement approval, rejection and plan version checks in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/34
Dependencies: SNT-007 (GitHub #7), SNT-032 (GitHub #32)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
approval/rejection services, plan versions and stale-input checks.

Required scope:
- Require explicit approval before an action is executable.
- Record approval/rejection, reason, timestamp and the version being approved.
- Invalidate or revalidate approval when relevant inputs/prerequisites change.

Acceptance criteria to demonstrate:
- A rejected action cannot execute.
- A stale plan cannot be approved silently.
- Approval does not itself claim a stock correction.
- Approval transitions remain valid after restarting the application.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-035"></a>

### SNT-035: Implement verified outcome recording and action effects

```text
Implement SNT-035: Implement verified outcome recording and action effects in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/35
Dependencies: SNT-017 (GitHub #17), SNT-025 (GitHub #25), SNT-027 (GitHub #27), SNT-034 (GitHub #34)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
outcome forms/services and separate simulator action-effect execution.

Required scope:
- Implement forms/services for actual duration, observations, success/failure and verified resolution.
- Provide a separate simulator execution path for Count, Verify, Relocate, Defer and Process Repair effects.
- Make synthetic outcomes explicit; preserve audit trails and do not credit an ineffective repair as a successful correction.

Acceptance criteria to demonstrate:
- Unapproved actions cannot apply effects.
- A Count returns an observation rather than reading hidden truth into the controller beforehand.
- Simulated physical effects obey conservation and declared success probabilities.
- Failed actions and unresolved findings remain visible.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-036"></a>

### SNT-036: Close the feedback loop and replan after outcomes

```text
Implement SNT-036: Close the feedback loop and replan after outcomes in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/36
Dependencies: SNT-020 (GitHub #20), SNT-026 (GitHub #26), SNT-028 (GitHub #28), SNT-035 (GitHub #35)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
verified feedback, idempotent completion, released reservations and replanning.

Required scope:
- Persist verified outcomes, update bounded memory and release unused reservations.
- Charge actual time once and plan only against the remaining shift capacity.
- Handle follow-up actions, deadlines, failed work and reopened cases.

Acceptance criteria to demonstrate:
- A verification result changes the next plan through its observation.
- Replaying the same completion event does not charge time or update memory twice.
- Failed resolution does not close the case as successful.
- History links the old plan, outcome and new plan.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-037"></a>

### SNT-037: Build the operational overview and case-history views

```text
Implement SNT-037: Build the operational overview and case-history views in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/37
Dependencies: SNT-033 (GitHub #33), SNT-036 (GitHub #36)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
operational overview, case history and dated verified/estimated summaries.

Required scope:
- Show unresolved cases, critical workload, planned/actual minutes, review deadlines and data freshness.
- Distinguish operational estimates, verified audit summaries and evaluator-only simulation metrics.
- Provide case and shift histories with filters and drill-through.

Acceptance criteria to demonstrate:
- Counts and durations reconcile with persisted records.
- Empty/undefined metrics are labelled rather than shown as zero.
- A user can follow one case from import to outcome and replanning.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-038"></a>

### SNT-038: Implement configuration, reset and export controls

```text
Implement SNT-038: Implement configuration, reset and export controls in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/38
Dependencies: SNT-007 (GitHub #7), SNT-017 (GitHub #17), SNT-032 (GitHub #32), SNT-036 (GitHub #36)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
validated configuration, scoped demo reset and CSV/JSON exports.

Required scope:
- Expose supported labour, cost, scenario and threshold settings with validation and versioning.
- Allow per-session synthetic reset without changing saved experiment evidence or another session.
- Export plans and histories in documented CSV/JSON formats.

Acceptance criteria to demonstrate:
- Configuration changes create a traceable version and invalidate stale plans where necessary.
- Reset affects only the intended synthetic session.
- Exported plans reproduce the values shown in the application.
- Unknown/unsafe configuration values are rejected.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-039"></a>

### SNT-039: Audit hidden-truth, timing and UI data boundaries

```text
Implement SNT-039: Audit hidden-truth, timing and UI data boundaries in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/39
Dependencies: SNT-021 (GitHub #21), SNT-036 (GitHub #36), SNT-037 (GitHub #37)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
service-boundary audit and meaningful truth/future-label leakage checks.

Required scope:
- Inspect controller/planner inputs, feature construction, operational screens and logs for truth/future leakage.
- Keep training-label export and evaluator access separate and explicit.
- Add checks at the shared service boundary rather than relying on screen hiding.

Acceptance criteria to demonstrate:
- Changing hidden truth without changing observations cannot alter a current controller decision.
- Future events and fault IDs cannot enter risk features.
- Only evaluator/simulator services read physical truth for their stated purposes.
- The operational UI never reveals private evaluator columns.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-040"></a>

### SNT-040: Implement fair baseline policies

```text
Implement SNT-040: Implement fair baseline policies in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/40
Dependencies: SNT-023 (GitHub #23), SNT-024 (GitHub #24), SNT-025 (GitHub #25), SNT-028 (GitHub #28), SNT-030 (GitHub #30)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
baseline policy implementations and matched development-only models.

Required scope:
- Implement ABC counting, probability-only counting, greedy utility per minute and a conventional multi-action optimizer.
- Match shared observed inputs, costs, action effects, prerequisites, critical rules and audit reserves.
- Specify intended policy differences; fit a development-only baseline model without memory/decay when those features are excluded. Do not claim to reproduce commercial vendor products.

Acceptance criteria to demonstrate:
- All policies use the same labour accounting and external scenario conditions.
- The conventional optimizer uses matched actions/constraints without the proposed immune gate/memory mechanisms.
- Each baseline produces an inspectable plan and handles empty/infeasible cases.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-041"></a>

### SNT-041: Build the paired simulation experiment runner

```text
Implement SNT-041: Build the paired simulation experiment runner in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/41
Dependencies: SNT-017 (GitHub #17), SNT-036 (GitHub #36), SNT-039 (GitHub #39), SNT-040 (GitHub #40)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
paired simulation runner, deterministic exogenous draws and saved raw runs.

Required scope:
- Implement development seeds 1-10, fit days 1-45 and validation days 46-60; freeze before test seeds 101-130.
- Warm test runs for 60 days and score days 61-90; retain common exogenous draws keyed independently of policy call order.
- Use the declared observable candidate pool cap plus all critical cases and log runtime, configuration and unfinished runs.

Acceptance criteria to demonstrate:
- The same configuration/seed reruns reproducibly.
- Policies face paired demand/fault draws even when their actions change stock.
- Test seeds never tune models or thresholds.
- Saved raw outputs identify policy, seed, scenario, time and configuration version.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-042"></a>

### SNT-042: Implement and verify the four KPI calculations

```text
Implement SNT-042: Implement and verify the four KPI calculations in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/42
Dependencies: SNT-041 (GitHub #41)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
metrics implementation, raw components and hand-calculated metric fixtures.

Required scope:
- Implement proposal definitions for record accuracy, unnecessary physical intervention, high-consequence exposure and labour efficiency.
- Freeze the high-risk set independently of policy decisions; include all actual corrective time.
- Preserve the stated baselines/targets as hypotheses and keep raw numerators, denominators and units.

Acceptance criteria to demonstrate:
- Hand-calculated fixtures agree with all four formulas.
- Zero denominator produces undefined, not a fabricated zero.
- A zero exposure baseline uses absolute differences; nonpositive efficiency references avoid misleading ratios.
- Verify is excluded from the specified unnecessary Count/Relocate metric, but its time is charged.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-043"></a>

### SNT-043: Run normal and stress experiments with sensitivity checks

```text
Implement SNT-043: Run normal and stress experiments with sensitivity checks in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/43
Dependencies: SNT-041 (GitHub #41), SNT-042 (GitHub #42)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
saved normal/stress/sensitivity experiments and incomplete-run records.

Required scope:
- Run at least normal and stress/exception scenarios; retain proposal nominal, peak/half-labour and missing-data/correlated-fault runs for any related claims.
- Use 30 paired test seeds per claimed scenario.
- Vary A2-A5, durations, loss weights and ineffective repair; save failures as well as successes.

Acceptance criteria to demonstrate:
- Each scenario has saved inputs, matched baseline, result and metric.
- Claims state which configurations and completed seeds support them.
- Synthetic results are not described as warehouse savings.
- No favourable single run replaces the planned repeated evaluation.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-044"></a>

### SNT-044: Run immune-mechanism ablation experiments

```text
Implement SNT-044: Run immune-mechanism ablation experiments in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/44
Dependencies: SNT-041 (GitHub #41), SNT-042 (GitHub #42)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
matched individual/combined ablation configuration and saved results.

Required scope:
- Disable corroboration, decay and memory individually and together with matched optimizer/costs/budgets.
- For combined removal, fit the matched risk model without those features on development data.
- Retain critical response and the same audit reserve; predeclare the comparison.

Acceptance criteria to demonstrate:
- Each ablation change is recorded and reproducible.
- Differences cannot be attributed to changed labour or action prerequisites.
- Negative or unchanged results are retained.
- The team states when a simpler policy performs as well or better.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-045"></a>

### SNT-045: Summarize results, uncertainty and limitations

```text
Implement SNT-045: Summarize results, uncertainty and limitations in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/45
Dependencies: SNT-043 (GitHub #43), SNT-044 (GitHub #44)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
result aggregation, paired intervals, raw-unit tables and limitations.

Required scope:
- Produce raw counts, means, paired differences, run ranges and paired-bootstrap 95% intervals.
- Use consistent normalization and retain raw units alongside indices.
- Create result tables/figures with scenario, seed count, assumptions, runtime and limitations.

Acceptance criteria to demonstrate:
- Intervals are described as simulation variability, not field uncertainty.
- All tables trace to saved raw results and configuration hashes/versions.
- Targets and measured results occupy separate fields.
- Missing/incomplete runs and failure conditions are disclosed.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-046"></a>

### SNT-046: Build the evaluation screen and evidence export

```text
Implement SNT-046: Build the evaluation screen and evidence export in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/46
Dependencies: SNT-006 (GitHub #6), SNT-038 (GitHub #38), SNT-045 (GitHub #45)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
evaluation UI wired to real saved experiments and exportable evidence.

Required scope:
- Show recorded policy comparisons, normal/stress scenarios, four KPIs and ablation summaries.
- Separate quick interactive illustrative runs from the saved full benchmark evidence.
- Export the input/configuration/result/metric bundle used by report and video.

Acceptance criteria to demonstrate:
- Displayed results match saved experiment artifacts.
- A change of scenario cannot leave an old result labelled as a new run.
- Long experiments have a clear status or are precomputed and labelled.
- The UI does not substitute target values for measured outcomes.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-047"></a>

### SNT-047: Test the complete user workflow and regression cases

```text
Implement SNT-047: Test the complete user workflow and regression cases in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/47
Dependencies: SNT-013 (GitHub #13), SNT-031 (GitHub #31), SNT-038 (GitHub #38), SNT-039 (GitHub #39), SNT-046 (GitHub #46)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
complete workflow checks, regression evidence and linked defect fixes.

Required scope:
- Exercise import, case review, planning, approval, completion, feedback, export and restart as one workflow.
- Test malformed imports, missing model, correlated alerts, budget exhaustion, critical overload, solver failure and stale plans.
- Record fixes as linked issues and rerun affected checks.

Acceptance criteria to demonstrate:
- A teammate can complete the workflow from a clean synthetic session.
- No unresolved blocker causes hidden data loss, unapproved action or invalid budget use.
- Regression evidence covers the proposal stock, duplicate-import, leakage and relocation safeguards.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-048"></a>

### SNT-048: Review demo privacy, access and session isolation

```text
Implement SNT-048: Review demo privacy, access and session isolation in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/48
Dependencies: SNT-009 (GitHub #9), SNT-038 (GitHub #38)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
demo data/access review, session isolation and privacy documentation.

Required scope:
- Remove personal/customer identifiers and worker-scoring features; review logs and uploaded-file retention.
- Use synthetic public demonstration data and protect editing/reset scope between sessions.
- Document demo access, any login details and operational limitations.

Acceptance criteria to demonstrate:
- The public demo exposes no secrets or real confidential records.
- Separate sessions cannot overwrite each other unnoticed.
- Reset and download behaviour is documented.
- The privacy note describes actual implementation rather than hypothetical guarantees.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-049"></a>

### SNT-049: Deploy the integrated MVP and verify evaluator access

```text
Implement SNT-049: Deploy the integrated MVP and verify evaluator access in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/49
Dependencies: SNT-009 (GitHub #9), SNT-047 (GitHub #47), SNT-048 (GitHub #48)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
approved host configuration, integrated release and fresh-browser access checks.

Required scope:
- Deploy the reviewed complete application with model/configuration versions and required runtime files.
- Verify persistence/restart behaviour on the chosen host and provide understandable errors if services fail.
- Test the link from a fresh browser/device with the evaluator access instructions.

Acceptance criteria to demonstrate:
- A reviewer can open the application and run a complete scenario without installing software.
- Core computation matches the recorded release.
- Links and necessary credentials work outside the developers own sessions.
- The team records deployment limits and a video demonstration fallback.

For remote hosting/submission actions, follow the current user's authorization and available access. Prepare and verify the concrete artifact/link first. Do not claim publication, working access or submission without observing the outcome.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-050"></a>

### SNT-050: Record additional validation and implementation evidence

```text
Implement SNT-050: Record additional validation and implementation evidence in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/50
Dependencies: SNT-003 (GitHub #3)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
docs/ validation-evidence records with actual sources, method and limitations.

Required scope:
- Collect credible validation evidence since Round 1: new verified sources, documented workflow checks or permission-based stakeholder feedback if available.
- Record source dates, method, actual findings and implications for assumptions.
- Do not invent interviews, warehouse measurements or user-testing claims when access is unavailable.

Acceptance criteria to demonstrate:
- Every claimed new finding has a traceable source or actual record.
- The report distinguishes problem evidence from simulation evidence.
- Any participant information is handled with consent and privacy.
- The team records what remains unvalidated.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-051"></a>

### SNT-051: Prepare architecture and nature-lens defence material

```text
Implement SNT-051: Prepare architecture and nature-lens defence material in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/51
Dependencies: SNT-003 (GitHub #3), SNT-039 (GitHub #39), SNT-044 (GitHub #44)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
built-system diagram, nature-to-code mapping and oral-defence notes.

Required scope:
- Update the architecture to the built system rather than the original plan.
- Map innate response, activation, memory and regulation to concrete implemented rules and code locations.
- Explain analogy limits and where simpler methods are suitable, supported by ablation findings.

Acceptance criteria to demonstrate:
- The diagram matches actual data boundaries and execution flow.
- Each biological mapping has a demonstrable software effect.
- No claim implies literal immune-system simulation.
- All three members can explain the mechanism and limitations.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-052"></a>

### SNT-052: Write the five-page Round 2 technical report

```text
Implement SNT-052: Write the five-page Round 2 technical report in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/52
Dependencies: SNT-045 (GitHub #45), SNT-049 (GitHub #49), SNT-050 (GitHub #50), SNT-051 (GitHub #51)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
report source/artifact and traceable experiment/reference inputs.

Required scope:
- Write the six official sections: Problem and validation; Solution and architecture; Nature lens; Prototype and testing; Feasibility and impact; Disclosures and references.
- Include actual baseline/stress results, 2-4 KPIs and a short technical/operational/financial/business/risk-and-sustainability snapshot table.
- Declare datasets, libraries, APIs, AI tools, member contributions, privacy and remaining limitations.

Acceptance criteria to demonstrate:
- Main report is at most five pages excluding references; substantive disclosures remain in the body.
- Every performance statement traces to an experiment and synthetic assumptions are labelled.
- One architecture diagram and reproducible access/run instructions are present.
- Each member reviews technical claims and AI disclosure is retained.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-053"></a>

### SNT-053: Record the narrated demonstration video

```text
Implement SNT-053: Record the narrated demonstration video in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/53
Dependencies: SNT-045 (GitHub #45), SNT-049 (GitHub #49), SNT-051 (GitHub #51)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
narrated demo script, actual screen recording and version/result references.

Required scope:
- Prepare and record a spoken screen demonstration of the actual released application.
- Cover the problem, solution, running mechanism, normal/stress baseline results, limitations and rollout needs.
- Show changed inputs/budget affecting computation and include the approval/outcome feedback loop.

Acceptance criteria to demonstrate:
- Video is no longer than five minutes and supplied as a video file.
- Core mechanism is demonstrated live rather than only in slides or still images.
- Shown results and version match the saved release evidence.
- Narration distinguishes assumptions, simulation results and unvalidated deployment benefits.

Use only actually generated experiment evidence for results. If runs have not completed, implement the reproduction path and report the missing evidence; never fill the gap with targets or invented numbers.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-054"></a>

### SNT-054: Package the release, README and disclosures

```text
Implement SNT-054: Package the release, README and disclosures in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/54
Dependencies: SNT-049 (GitHub #49), SNT-052 (GitHub #52), SNT-053 (GitHub #53)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
release package, short prototype README, development README and disclosure records.

Required scope:
- Create a reproducible release with source revision, dependency versions, example data, model/configuration references and experiment artifacts.
- Write the short submission README with prototype link, any login details, reset instructions and known limits.
- Retain a development README with installation, tests and benchmark reproduction.

Acceptance criteria to demonstrate:
- The prototype link and instructions work for a teammate starting fresh.
- Report, video and demo refer to the same recorded release.
- Tool/data licences and AI contributions are declared.
- Private data and secrets are excluded from shared artifacts.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-055"></a>

### SNT-055: Perform independent final review and explanation rehearsal

```text
Implement SNT-055: Perform independent final review and explanation rehearsal in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/55
Dependencies: SNT-054 (GitHub #54)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
independent review checklist, corrected inconsistencies and rehearsal evidence.

Required scope:
- Have each member check a component they did not primarily implement.
- Rehearse five actions, uncertainty, shared repairs, reservations, constraints, baseline fairness, nature limits and KPI meanings.
- Check report length, video length, link access and disclosure consistency.

Acceptance criteria to demonstrate:
- All three members can explain the full workflow and their reviewed code.
- Any unsupported claim or mismatch is corrected before submission.
- A fresh-access reviewer can find and inspect all deliverables.
- No blocker remains untracked.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

<a id="snt-056"></a>

### SNT-056: Assemble and submit the Round 2 deliverables

```text
Implement SNT-056: Assemble and submit the Round 2 deliverables in AshfakAhmath/sentinel-inventory.
Live issue: https://github.com/AshfakAhmath/sentinel-inventory/issues/56
Dependencies: SNT-055 (GitHub #55)

Before editing, read AGENTS.md, PROJECT_GUIDE.md, README.md, CONTRIBUTING.md,
applicable scoped instructions, the live issue and its dependency evidence.
Inspect git status, the current branch and existing code. Preserve other members'
work. Reuse approved architecture, schemas and services; do not recreate an
already working component. If a dependency or shared contract is absent, identify
the exact blocker or use only an explicitly agreed temporary interface. Do not
mark a dependency complete merely because a file or mock exists.

Work only on this task. Likely areas (follow the established architecture):
submission folder/checklist, verified links and actual submission confirmation.

Required scope:
- Place the technical report PDF, short prototype README/link and narrated video file in one Google Drive folder.
- Set the folder to Anyone with the link - Viewer and submit the folder URL through the official portal.
- Verify the deadline of 14 December 2026, 11:59 PM from the supplied brief and retain submission confirmation; allow a buffer.

Acceptance criteria to demonstrate:
- All required items are accessible from the submitted folder without developer setup.
- The final prototype URL is correct and tested.
- Submission confirmation/time is recorded by the team.
- Folder permissions, required files and submission confirmation are independently checked by a second member.

For remote hosting/submission actions, follow the current user's authorization and available access. Prepare and verify the concrete artifact/link first. Do not claim publication, working access or submission without observing the outcome.

Preserve the guide's scientific and operational constraints: observed inputs only
for control; verified feedback; critical bypass; human approval; action
prerequisites; one shared repair charge; correct time/reservation accounting.
Label assumptions and synthetic data, preserve AI disclosures and report actual
verification rather than expected or invented results. Apply these constraints
where this task interacts with them, without implementing unrelated backlog work.

Run the meaningful checks appropriate to this change. Update affected documentation
and the project guide if an approved interface or implementation fact changes.
Finish with: files changed, behaviour implemented, acceptance evidence, commands
actually run and their outcomes, limitations/blockers, and next steps for the
implementer and designated PR reviewer. Default to local, uncommitted changes;
leave commit, push, PR and merge actions to the member unless explicitly requested.
```

