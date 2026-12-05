# Sentinel 2.0 MVP architecture

Status **Proposed, pending team review**. This SNT-003 draft elaborates the
[project baseline](../PROJECT_GUIDE.md#4-architecture-baseline-and-boundaries).
The current Streamlit entry point provides six screens with a read-only example adapter. The workflows
below are planned. SNT-004 owns shared records, signatures, and error semantics
once the architecture has been reviewed.

## Boundaries and data flow

```mermaid
flowchart TD
    CSV["Warehouse CSV exports"] --> Import
    subgraph Sim["Simulator run workspace"]
        Truth[("Private run state: physical stock, injected faults, future scenario events")]
        Engine["Simulator: advance clock and apply action effects"]
        Truth <-->|Read and update| Engine
    end
    subgraph Observed["Observed data"]
        Import["Validate and normalize available observations"]
        Store[("Operational state: observations, plans, approvals, outcomes")]
        Import --> Store
    end
    subgraph Application["Application"]
        UI["Streamlit operations screens"]
        Service["Application services: lifecycle and transactions"]
        UI <-->|Commands and responses| Service
    end
    Engine -->|Current observed projection| Import
    Store <-->|Operational records| Service
    Service -->|Decision-time observations and verified history| Controller["Controller: evidence, critical rules and risk"]
    Controller -->|Observed case assessments| Planner["Planner: eligibility, utility and labour"]
    Service -->|Shift capacity and existing commitments| Planner
    Planner -->|Feasible proposal or explicit failure| Service
    Service -->|Approved actions in simulation| Engine
    Engine -->|Action findings available after work| Service
    Truth -->|Restricted read for audited labels and scoring| Eval["Evaluator and offline label generation"]
    Store -->|Run decisions and observed outcomes| Eval
    Eval --> Results[("Saved benchmark summaries and run status")]
    Results --> Review["Evaluation screen"]
```

The simulator owns the private state within each run. The simulator engine reads
and updates it. The evaluator and offline label generation read the required truth
for scoring and audited targets. They keep labels apart from decision-time
features. A fitted, versioned model can serve the controller. Physical balances,
fault IDs, future events and scoring artifacts stay outside operational service
requests, policy inputs, operational reads and exports. Evaluation displays
saved summaries. Benchmark scores never feed back into the operational workflow.

Streamlit displays responses and submits commands. Reusable Python services
validate and persist lifecycle transitions in the operational store (planned
SQLite). The experiment runner uses the same observed inputs and policy logic as
the app. Its approved-action step models the approval gate for a benchmark.
The simulator emits findings only when the action has produced an observation.
The physical state remains in the simulation workspace even during a demo.

## Import through outcome

1. **Import.** Preview CSV validation and data quality, then confirm a valid
   import. Normalize accepted events and stock snapshots with timestamps,
   quantity units, provenance and missingness. Make repeated imports idempotent.
   Preserve negative recorded balances for critical investigation.
2. **Assess.** Build or update stable cases using observations available by the
   decision time. Group correlated evidence, apply decay and verified recurrence
   memory, and expose risk availability and model version. Critical rules bypass
   thresholds, corroboration and cooldown and route to investigation or the
   site's quality procedure. Ordinary costly counts require the validated risk
   threshold and two provenance groups. Give single-source high-consequence
   cases a Verify deadline within one shift.
3. **Plan.** Compare Verify, Count, Relocate, Defer and Process Repair over the
   shared eight-hour horizon. Relocate requires confirmed source, destination,
   quantity and handling checks. Repair requires a verified shared issue. Reserve
   critical work and the common 10% audit allowance before discretionary work.
   Reserve Verify time plus its longest eligible follow-up branch. Charge shared
   repair time and cost once per ticket. Report unserved mandatory cases and any
   capacity shortfall. Show solver status, a labelled feasible fallback if used,
   or explicit failure. Deferrals carry a reason and review deadline.
4. **Approve and execute.** The supervisor approves or rejects the exact action
   and plan version. Services reject stale approvals and recheck prerequisites
   and capacity before work starts. Critical response still passes through human
   approval or the site's quality procedure. Approval alone leaves a case open.
5. **Record and replan.** Log actual minutes and findings, including failed and
   unresolved work. Keep planned, reserved and actual minutes distinct. Charge
   actual work once, including travel, audits and repeated work, and release
   unused reservations. Apply verified findings and recurrence updates
   idempotently. Replan from the new observations and remaining capacity.
   Follow-up work still needs approval. Link the outcome, previous plan and
   replacement plan in history.

## Planned screens and application operations

Operation names describe user-facing responsibilities for SNT-004 to translate
into interfaces. Expected responses are design requirements.

| Screen | Application operation | Expected response |
| --- | --- | --- |
| Overview | Load shift overview | Latest import time, open and critical cases, overdue reviews, remaining capacity and dated verified summaries, or empty state |
| Imports | Preview import; confirm import | Validation errors and warnings, row and duplicate counts, then recorded batch/version and accepted or skipped totals |
| Exceptions (list and detail) | List cases; inspect case evidence | Filtered observed cases and detail with provenance, critical reason, deadline, missingness and risk or model-unavailable status |
| Shift Planner | Propose shift plan | Versioned selected and deferred actions, prerequisites, reservations, shared tickets, mandatory shortfalls and solver status |
| Outcomes (including approvals) | Decide action approval; record work outcome | Version-specific approval or rejection receipt, or stale/ineligible error; outcome receipt with verified findings, actual time, released capacity and replan status |
| Evaluation | Load benchmark results | Saved synthetic scenario and policy comparisons, run/config/model identifiers, metrics and incomplete or unavailable state |
| Configuration | Read configuration; save validated configuration | Current settings/version or validation errors; accepted version and affected plans made stale where required |
| History | Load workflow history | Trace from import and case through plan, approval, outcome and replan, or empty state |

Overview through Evaluation covers the SNT-006 navigation scope. Configuration
and History describe planned capabilities that may be embedded in those screens.
Screens show loading, empty, validation and unavailable states as applicable.

## Prototype assumptions and deferred integrations

Each SKU has one active lot and one assigned bin in the prototype. Multiple SKUs
can share a bin. A misplaced lot can be observed and investigated even though it
has a single assigned bin. This scope keeps the recorded inventory comparison
and relocation checks tractable. Multiple active lots, split balances and
detailed routing need additional reconciliation, eligibility and travel models.

The prototype is a CSV overlay for a legacy warehouse system. People provide
exports and execute approved work. Live WMS/ERP feeds and write-back, scanner or
sensor integration and automated dispatch need site-specific adapters, access
controls and reconciliation procedures. SNT-009 will verify hosting,
persistence and demo-session isolation. A local SQLite design alone provides no
evidence of hosted durability.

Public demo and benchmark data are synthetic. Scenario rates and action effects
are assumptions documented in the guide. The architecture makes no claims about
field calibration, savings or measured performance.

## Review and completion evidence

GitHub records SNT-001 as completed and the checkout contains merged setup PR
#57. The individual clone confirmations and reviewed contribution links were
not visible in the evidence inspected. Confirm those with the team before
recording full dependency verification.

Implementer **@sanurajv23** and designated reviewer **@kirushanth17** should walk
through the same case with **@AshfakAhmath**. Use an illustrative critical expiry
alert to trace import, critical bypass, labour reservation, supervisor approval,
verification, actual time, unused reservation release and replan. Have each
member identify where physical truth lives, which screens use observed or
benchmark results, and which warehouse integrations are deferred. Record the
walkthrough and decisions in the PR before treating this draft as the baseline
for SNT-004.

Codex assisted with drafting and local documentation checks. No simulation,
warehouse validation or team walkthrough was performed for this draft.

[SNT-003 issue](https://github.com/AshfakAhmath/sentinel-inventory/issues/3) ·
[SNT-001 dependency](https://github.com/AshfakAhmath/sentinel-inventory/issues/1) ·
[Setup PR #57](https://github.com/AshfakAhmath/sentinel-inventory/pull/57)
