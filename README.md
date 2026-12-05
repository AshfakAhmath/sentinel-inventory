# Sentinel 2.0

Uncertainty-aware corrective action planning for warehouse inventory.

Sentinel aims to help warehouse supervisors decide which inventory exceptions to
investigate, which corrective action to take and how to allocate limited staff
time. The proposed controller considers **Verify, Count, Relocate, Defer and
Process Repair**. Its immune-inspired rules combine critical escalation,
corroboration of evidence, information decay and verified outcome memory.

## Development status

This repository is at the **foundation stage** of the NEXUS 2026 Ideathon MVP.
It contains the contribution workflow, shared project guide, AI task prompts,
and the reproducible Python 3.13 / Streamlit local environment bootstrap
([SNT-002](https://github.com/AshfakAhmath/sentinel-inventory/issues/2)).
The [shared schema and interface proposal](docs/data-contract.md) is available
for review. The Streamlit shell opens Overview, Imports, Exceptions, Shift
Planner, Outcomes and Evaluation with labelled example responses. Versioned
storage (`StateStore` and local `SQLiteStateStore`) is implemented for imports,
cases, plans, approvals, outcomes, configurations, model references and
experiment runs ([storage notes](docs/storage.md)); durable hosted persistence
still depends on [SNT-009](https://github.com/AshfakAhmath/sentinel-inventory/issues/9).
The [SNT-009 deployment runbook](docs/deployment.md) describes the Fly.io setup
and the separate synthetic workspace used to verify persistence and reset.
The ingestion, controller, risk model, optimizer, simulator and screen-service
integrations are not yet implemented. No model performance or warehouse savings have been
demonstrated in this repository.

The [SNT-005 five-case fixture](data/examples/README.md) provides labelled
synthetic arithmetic inputs, saved expected outputs and independent checks.
It does not establish planner implementation or experimental performance.

The planned workflow is:

```text
Import records -> Validate data -> Review exceptions -> Plan corrective work
    -> Supervisor approval -> Record verified outcomes -> Update and replan
```

## Team

- [AshfakAhmath](https://github.com/AshfakAhmath)
- [sanurajv23](https://github.com/sanurajv23)
- [kirushanth17](https://github.com/kirushanth17)

All three members rotate through application, controller, data and evaluation
tasks. Each implementation issue has one coordinating implementer and a different
teammate designated to review the pull request. The GitHub issue records the
current assignment; this table does not assign permanent subsystem ownership.

## Repository structure

```text
sentinel-inventory/
|-- .github/
|   `-- pull_request_template.md
|-- .streamlit/
|   `-- config.toml          # Non-secret Streamlit configuration
|-- configs/                 # Future versioned scenario and controller settings
|-- data/
|   `-- examples/            # Small, clearly labelled synthetic examples
|-- docs/
|   |-- AI_TASK_PROMPTS.md   # Exact prompts for all 56 coded tasks
|   |-- development.md       # Local environment setup and commands (SNT-002)
|   `-- storage.md           # Versioned StateStore and SQLite backend notes (SNT-007)
|-- sentinel/
|   |-- __init__.py          # Package bootstrap
|   |-- interfaces.py        # Shared application ports (SNT-004)
|   |-- schemas.py           # Typed records and contract validation (SNT-004)
|   |-- shell.py             # Read-only shell adapter (SNT-006)
|   |-- sqlite_store.py      # SQLite implementation of StateStore (SNT-007)
|   `-- storage.py           # Replaceable storage interface and envelopes (SNT-007)
|-- tests/
|   |-- test_contract.py     # SNT-004 contract checks
|   |-- test_environment.py  # Environment and bootstrap launch checks
|   |-- test_shell.py        # SNT-006 shell navigation checks
|   |-- test_storage.py      # SNT-007 persistence, transaction, and version checks
|   `-- test_worked_shift.py # SNT-005 arithmetic fixture checks
|-- .env.example             # Sanitised local environment variable template
|-- .gitignore
|-- .python-version          # Supported Python version (3.13)
|-- AGENTS.md                # AI-agent entry instructions
|-- CONTRIBUTING.md
|-- PROJECT_GUIDE.md         # Shared technical context and task index
|-- README.md
|-- app.py                   # Streamlit application shell (SNT-006)
|-- pyproject.toml           # Python 3.13 project and pytest configuration
|-- requirements.txt         # Pinned runtime dependencies
`-- requirements-dev.txt     # Pinned development and test dependencies
```

Empty implementation directories contain `.gitkeep` so Git can track their
intended locations. Future modules and dependencies will be added through their
own issues.

## Start contributing

1. Accept the repository invitation if you have been invited as a collaborator.
2. Clone the shared repository:

   ```shell
   git clone https://github.com/AshfakAhmath/sentinel-inventory.git
   cd sentinel-inventory
   ```

3. Read [CONTRIBUTING.md](CONTRIBUTING.md), select a ready issue and check its
   dependencies before creating a task branch.
4. Set up the reproducible **Python 3.13** virtual environment (see
   [docs/development.md](docs/development.md) for full details and macOS/Linux
   commands):

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -r requirements-dev.txt
   ```

5. With `.venv` active, run the [shared syntax, import and test checks](docs/development.md#standard-commands)
   before review. Launch the Streamlit app when needed with `python -m streamlit run app.py`.

Keep `.venv/`, `.env`, `.streamlit/secrets.toml`, local SQLite files, and
private data out of version control. Use `.env.example` as a sanitised template
for local overrides.

## Work with an AI coding agent

Start with [PROJECT_GUIDE.md](PROJECT_GUIDE.md), the shared reference for the
project purpose, architecture baseline, contracts, mechanisms, formulas,
assumptions, evaluation and competition requirements.

Then open [AI_TASK_PROMPTS.md](docs/AI_TASK_PROMPTS.md), find your assigned code
and copy that task's complete prompt into the agent. Give it access to this
checkout and the live issue. The agent should read [AGENTS.md](AGENTS.md), inspect
the current implementation and check dependencies before editing.

Some editors discover `AGENTS.md` automatically; otherwise explicitly ask the
agent to read it. Implement one task at a time, coordinate shared contracts and
review generated work. The prompt catalogue is a starting snapshot, not evidence
that a dependency or feature is already complete.

## Task tracking

- [All project issues](https://github.com/AshfakAhmath/sentinel-inventory/issues)
- [MVP milestones](https://github.com/AshfakAhmath/sentinel-inventory/milestones)
- [SNT-001: Repository and contribution workflow](https://github.com/AshfakAhmath/sentinel-inventory/issues/1)
- [SNT-003: Architecture and application boundaries](https://github.com/AshfakAhmath/sentinel-inventory/issues/3)
- [SNT-004: Shared records and interfaces](https://github.com/AshfakAhmath/sentinel-inventory/issues/4)

Task codes such as `SNT-013` identify backlog tasks. GitHub issue numbers such as
`#13` are assigned by GitHub and should be checked rather than assumed to match.

## Data, evidence and AI assistance

Commit only small, clearly labelled synthetic examples in `data/examples/`.
The [CSV import guide](docs/csv-imports.md) links to stock, movement and verified-count
templates and explains how to prepare the files.
Keep raw/private warehouse exports, credentials and local runtime data out of
version control. The ignore rules reserve `data/raw/`, `data/private/`,
`data/local/`, `data/generated/` and `runs/` for local files; review any deliberate
addition of experiment evidence separately.

Label assumptions, illustrative examples and measured results distinctly.
Simulation results do not establish real warehouse savings. During
implementation, keep hidden simulator truth separate from controller inputs.

AI tools may assist development. Authors must review and understand their output,
record relevant assistance in pull requests and include it in competition
disclosures. Preserve original authorship, cite third-party sources and avoid
individual worker-scoring features.
