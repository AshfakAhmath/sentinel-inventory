# Five-case worked shift (SNT-005)

This is a **synthetic arithmetic fixture with illustrative assumptions**, not an
experimental performance result, fitted model, field observation or evidence of
warehouse savings. Its source is [PROJECT_GUIDE.md section 8](../../PROJECT_GUIDE.md#8-canonical-five-case-arithmetic-fixture).

For stock, movement and verified-count examples, see the [SNT-010 CSV guide](../../docs/csv-imports.md).

- [worked_shift.py](worked_shift.py) holds the assumed inputs using the merged
  SNT-004 `ExceptionCase`, `ActionOption`, `RepairTicket` and `ShiftRequest` records.
  It contains no optimizer, utility service or execution logic.
- [worked_shift_expected.json](worked_shift_expected.json) holds independently
  specified expectations, including mandatory work, audit allowance, eligibility,
  utilities and every discretionary combination. It is an oracle for tests, not
  an input to any controller or planner.
- [test_worked_shift.py](../../tests/test_worked_shift.py) calculates utilities
  and enumerates the permitted choices without importing planner code. A separate
  check constructs an illustrative feasible `Plan` using the existing record;
  it does not report a real solver result or create an approval or outcome.

## Assumptions and restricted choices

All IDs, dates, evidence summaries and the pre-shift verified finding are invented
synthetic examples. The fixed instant is 2026-01-01 08:00 UTC, with review deadlines
50 minutes later. The eight-hour loss horizon is distinct from the 50-minute labour
allowance. Labour costs LKR 1/minute, disruption is zero and travel is included in
durations. Gross benefits already include uncertainty; multiplying by the assumed
probabilities again would be incorrect. Model probabilities remain unavailable in
the shared `RiskEstimate` records; the proposal probabilities are labelled
separately in `ASSUMED_PROBABILITIES`. No calibration or threshold is inferred.

The permitted actions are deliberately restricted to the proposal's small
arithmetic example. Additional Verify/Count/Relocate/Repair alternatives have no
declared benefit, eligibility or follow-up model here. They are omitted rather
than assigned invented values. This restriction is not a general operational
eligibility policy.

| Case | Shown action and assumptions | Expected net utility (LKR) |
| --- | --- | ---: |
| A | Expired lot in an active bin: mandatory Verify, 3 minutes. Critical escalation bypasses probability and corroboration. No priced benefit or follow-up branch is credited. | Unpriced; mandatory |
| B | Confirmed high-value location mismatch: Relocate, 12 minutes, expected gross benefit 80; assumed p(record error) = 0.80. Source, destination, quantity, handling, skill and zone checks are assumed already satisfied. High value or probability alone does not authorize relocation. | 68 |
| C | Five failed reads from one scanner: one device/process evidence group, not five independent sources. An assumed pre-shift verified device inspection permits one shared repair ticket, 20 minutes, gross benefit 70; assumed p(device/process fault) = 0.70, distinct from p(record error). | 50 |
| D | Corroborated quantity concern: Count, 8 minutes, gross benefit 36; assumed p(record error) = 0.60. Two independent provenance groups and Count/skill/zone eligibility are assumed; this does not establish a validated threshold. | 28 |
| E | Weak slow-mover alert: only Defer, zero work/utility; assumed p(record error) = 0.20. There is no valued intervention in this reduced example. | 0 |

B, C and D may instead Defer; every Defer has a reason and review deadline.
A has an explicitly ineligible Defer option to retain the critical-capacity rule:
no feasible combination can defer its mandatory Verify. In an overloaded real
shift, report the unserved critical work instead of silently displacing it.
Skill/zone eligibility is assumed for the discretionary actions. All actions
still need human approval before execution; the fixture grants none.

C's case action carries gross benefit 70 and zero direct minutes/disruption.
Its ticket alone carries the 20 minutes, with no extra non-labour ticket cost.
Charge each unique ticket once: 70 - 1*20 = 50. The assumed pre-shift finding
supports repair eligibility, not proof that repair succeeds. It is not generated
by the planned work, and the fixture never updates recurrence memory.

## Capacity and expected combinations

Ten percent of 50 minutes is 5 minutes. Rounding up to a whole 8-minute audit count
reserves one count (8 minutes), rather than reserving only 5 or an additional 5+8.
The audit is separate from A-E, with no overlap with D's discretionary count.
After A's 3 minutes, discretionary capacity is 50 - 8 - 3 = **39 minutes**.

| Discretionary selection | Utility (LKR) | Discretionary minutes | Total reserved minutes, including A and audit | Fits 50? |
| --- | ---: | ---: | ---: | --- |
| None | 0 | 0 | 11 | Yes |
| B | 68 | 12 | 23 | Yes |
| C | 50 | 20 | 31 | Yes |
| D | 28 | 8 | 19 | Yes |
| B+C | **118** | **32** | **43** | Yes |
| B+D | 96 | 20 | 31 | Yes |
| C+D | 78 | 28 | 39 | Yes |
| B+C+D | 146 | 40 | 51 | No |

The unique expected optimum is B+C, with D and E deferred, 7 minutes unused, and
A's Verify mandatory. Greedy utility/minute ranks B (68/12), D (28/8), C (50/20).
It takes B then D, leaving 19 discretionary minutes, so C cannot fit: utility 96.
B+C+D needs 40 discretionary minutes, exceeding the 39-minute allowance by one.
The objective compares discretionary utility only; A and the audit are fixed,
unpriced work, not zero-cost work or optional benefits.

These are **planned/reserved** minutes, not recorded actual labour. No action has
been executed. Actual audit, verification, repair, travel and repeat work must be
recorded after execution and charged once by the future ledger. No later finding,
hidden physical balance, future outcome or benchmark score enters these case
assessments. This fixture does not implement lifecycle, approval, outcome,
memory, action eligibility or reservation services.

## Verification and handoff

From the repository root, in the documented Python 3.13 development environment:

```shell
python -m pytest tests/test_worked_shift.py -v
python -m pytest
git diff --check
```

The targeted checks compare all eight computed combinations with the saved
expectations, check the unique optimum and greedy choice, validate the restricted
actions and reserves, and exercise compatibility with shared records. They do
not call `Operations.plan_shift`; SNT-031 will compare the implemented planner
against this oracle. Keep the expected-output file outside planner inputs.

Local observations on 2026-12-05 (Python 3.12.10 / pytest 8.3.3, outside the
supported Python 3.13 environment; no `.venv` was present):

| Command actually run | Observed outcome |
| --- | --- |
| `python -m pytest tests/test_worked_shift.py -v` | 6 passed |
| `python -m pytest tests/test_contract.py tests/test_worked_shift.py -v` | 8 passed |
| `python -m pytest` | Stopped during collection: `ModuleNotFoundError: No module named 'pandas'` in `tests/test_environment.py` |
| `git diff --check` | Passed for tracked changes |

These observations verify the arithmetic and shared-record examples on the
available interpreter. They do not establish a passing supported-environment
suite. No manual Streamlit launch or planner integration check was run; neither
application code nor a planner service is implemented by this change.

Dependency evidence inspected on 2026-12-05: SNT-004 [PR #62](https://github.com/AshfakAhmath/sentinel-inventory/pull/62)
was merged at `9b726516047f4d47b144513ff1d226e2bf7a0e20`, with an APPROVED
review by @AshfakAhmath, and [issue #4](https://github.com/AshfakAhmath/sentinel-inventory/issues/4)
was closed. This fixture reuses its `snt-004.draft1` contract without modifying
shared types. The architecture and contract documents still record a pending
team walkthrough/sign-off; those statements are not superseded by this fixture.
Resolve that documented review status with the team before merging dependent work.

SNT-005 implementer **@AshfakAhmath** should review the synthetic assumptions,
rerun checks in the supported environment and record the actual output in the
PR. Designated reviewer **@sanurajv23** should independently check the arithmetic,
restricted choices, single ticket charge and mandatory/audit accounting. Later
planner integration must use the approved shared services and preserve approval,
critical bypass, relocation checks and verified-only feedback.

Codex assisted with the fixture, expected outputs, tests and documentation.
Members must review and understand them and retain this assistance in PR and
competition disclosures. No third-party dataset or new dependency was introduced.
