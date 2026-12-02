# Sentinel 2.0

Uncertainty-aware corrective action planning for warehouse inventory.

Sentinel aims to help warehouse supervisors decide which inventory exceptions to
investigate, which corrective action to take and how to allocate limited staff
time. The proposed controller considers **Verify, Count, Relocate, Defer and
Process Repair**. Its immune-inspired rules combine critical escalation,
corroboration of evidence, information decay and verified outcome memory.

## Development status

This repository is at the **foundation stage** of the NEXUS 2026 Ideathon MVP.
SNT-001 establishes the repository structure and contribution workflow. The
folders below are placeholders for implementation tasks; they do not yet form a
runnable application. No model performance or warehouse savings have been
demonstrated in this repository.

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
|-- configs/                 # Future versioned scenario and controller settings
|-- data/
|   `-- examples/            # Small, clearly labelled synthetic examples
|-- docs/                    # Architecture, assumptions and development evidence
|-- sentinel/                # Future application and decision-control modules
|-- tests/                   # Future checks for implemented behaviour
|-- .gitignore
|-- CONTRIBUTING.md
`-- README.md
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

The supported Python version, dependencies and launch instructions will be
established in [SNT-002](https://github.com/AshfakAhmath/sentinel-inventory/issues/2).
There is currently no application launch or test-suite command to run.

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
