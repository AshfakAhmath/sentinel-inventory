# Contributing to Sentinel 2.0

We use one shared repository with a short-lived branch for each task. Members
rotate across project areas rather than owning permanent subsystems. Each issue
has one coordinating implementer and a different teammate designated to review
the implementation.

## Shared context for AI-assisted tasks

Read [PROJECT_GUIDE.md](PROJECT_GUIDE.md) before implementing a task. It contains
the common technical baseline and links to all task prompts. Copy only your
assigned block from [AI_TASK_PROMPTS.md](docs/AI_TASK_PROMPTS.md) into the coding
agent, with access to this checkout and the live issue. Ask the agent to read
[AGENTS.md](AGENTS.md), inspect current code and respect other members' changes.

The live issue supplies current ownership, scope and dependency evidence.
Approved architecture and shared contracts supply implementation details. If a
task changes an agreed interface or a fact recorded in the guide, coordinate the
change and update the documentation in the same PR. A task prompt is not proof
that prerequisite work exists. Default AI output stays local and uncommitted
until the member reviews it and chooses the next Git steps.

## 1. Select and claim a ready issue

- Read the issue's scope, dependencies and acceptance criteria.
- Confirm that its dependencies are complete. If parallel work needs a temporary
  example response or interface, agree on that explicitly with affected teammates.
- Assign yourself only if ownership is available or a handover has been agreed.
- Keep one active implementation issue per person; pair when useful.
- Move the issue to **In progress** on the project board and update its status
  labels to reflect the same state. Labels alone do not automate board movement.

Use this board sequence when setting up the GitHub Project:

```text
Backlog -> Ready -> In progress -> Review -> Done
```

The current task backlog uses `status:backlog` and `status:ready`. The team should
add matching in-progress/review labels if it chooses to track those states with
labels as well. An issue's assignee coordinates delivery; everyone may contribute
to shared decisions and review work outside their latest implementation area.

## 2. Update main and create a task branch

Clone once, then work from that checkout. Save or finish pending local changes
before switching branches. For each new task:

```shell
git switch main
git pull --ff-only origin main
git switch -c feature/SNT-013-import-screen
```

Replace the example branch name with the code and a short description of your
task. Use `fix/` or `docs/` when appropriate. Create the branch from current
`main`, rather than reusing a completed task branch.

## 3. Implement and verify the task

- Keep the change focused on the issue's acceptance criteria.
- Coordinate shared schema or application-interface changes before dependent
  implementations merge.
- Connect the change to the existing application where the task requires it.
- Run the relevant checks for the implemented behaviour and record actual results.
  For documentation-only changes, inspect paths, links and formatting and run
  `git diff --check`.
- Distinguish assumed values, illustrative data and measured results. Do not
  replace missing evidence with invented results or confidence scores.
- Exclude secrets, private warehouse records, personal identifiers and local
  generated files. Keep intentional synthetic examples small and labelled.

Use the Python 3.13 environment in [docs/development.md](docs/development.md).
Run the documented shared syntax, import and test commands before review. Run
`python -m streamlit run app.py` when the Streamlit entry point needs manual
verification. Report the actual outcome of each check.

## 4. Review your changes, commit and push your branch

```shell
git status
git diff
git diff --check
```

Stage only the files relevant to your task, then commit with its task code:

```shell
git commit -m "SNT-013: connect import screen to validation"
git push -u origin feature/SNT-013-import-screen
```

The commit command above assumes you have already staged the intended files.
Use your own Git identity and an email associated with your GitHub account so
authorship is attributable. Check the staged diff with `git diff --cached` before
committing. Make additional focused commits when addressing review feedback.

## 5. Open a pull request into main

Use a title such as `[SNT-013] Connect import screen to validation`. Complete the
[pull request template](.github/pull_request_template.md) with:

- The task code and the actual GitHub issue number.
- What changed and how it satisfies the task.
- Commands or steps checked, observed results and relevant screenshots.
- Remaining limitations and any acceptance criteria that are still incomplete.
- Relevant AI assistance, third-party code, libraries or sources introduced.

Use `Closes #27` only when merging the PR will complete **all** criteria of issue
`#27`. Use `Refs #27` when it contributes to an issue that must remain open.
Task codes and GitHub issue numbers are separate identifiers; check the issue URL.
Mark the PR as a draft while it is not ready for review.

## 6. Review, address feedback and merge

Request review from the teammate designated in the issue. Copilot can provide an
additional review; another member should still check the acceptance criteria,
integration and evidence. The author must be able to explain the submitted work.

Push corrections to the same task branch so the existing PR updates. If `main`
has changed in a way that affects your work, update your branch using the team's
agreed merge/rebase approach, resolve conflicts and rerun the relevant checks.

Merge only when the acceptance criteria are satisfied, **Sentinel Python checks**
passes for the current pull request revision, review feedback is addressed, and
the designated teammate has approved that revision. Follow this rule manually
until GitHub enforces it through `main` protection.
Move the board item to **Review** while review is active.

## 7. Complete the issue and clean up

- Confirm that the change is integrated and its acceptance evidence is recorded.
- Close the issue and move its board item to **Done**. A valid `Closes #...` link
  can close it when the PR merges into the default branch; board automation must
  be configured separately or its status updated manually.
- Delete the merged task branch on GitHub. Switch your local checkout back to
  `main`, pull the latest changes and remove the local task branch when safe.
- Claim the next ready task in another project area when practical. Review the
  integrated application together regularly.

## SNT-001 completion evidence

The repository-setup PR is one part of SNT-001. Keep issue #1 open until all three
members can clone the repository and each has made a small reviewed contribution.
Examples include correcting setup instructions or clarifying a documented
workflow. Record the actual PR links and clone/access confirmations in the issue.
Use `Refs #1` for the setup PR if these team checks are still outstanding.

## AI assistance and research integrity

Review AI-generated code and documentation yourself, verify its claims and record
which tool assisted which part of the change. State any checks that were not run.
Keep these records available for the competition's tool and member-contribution
disclosures. Cite third-party work and do not claim synthetic experiments,
interviews or performance results that have not actually occurred.
