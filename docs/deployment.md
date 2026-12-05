# SNT-009 deployment and persistence check

The deployment target is one Fly.io Machine in Singapore with a 1 GB Fly Volume
mounted at `/var/lib/sentinel-demo`. The container runs the existing Streamlit
shell on Python 3.13. Fly Proxy provides the browser URL and HTTPS. The container
checks for the actual mount and opens the synthetic SQLite database before
starting Streamlit. A missing mount or unwritable database causes startup to
fail. The image contains application code and the non-secret Streamlit config.
The build context allowlist excludes local environments, Git metadata, datasets,
SQLite files and credentials.

Fly Volumes are local to one Machine and region. Keep a single Machine for this
SQLite demo. Deploys and host failures can interrupt access, and idle auto-stop
can make the next visit slower. Machine usage and provisioned disk can incur
charges. Volume deletion and host failure are different from restarting or
redeploying onto the same volume. See [Fly Volumes](https://fly.io/docs/volumes/overview/),
[Fly deployment configuration](https://fly.io/docs/reference/configuration/) and
[Fly pricing](https://fly.io/docs/about/pricing/).

## Demo workspace and evidence boundaries

The sidebar's **Demo storage check** appears when `SENTINEL_DEMO_DATA_DIR` is
configured. It uses a dedicated `sentinel-demo.sqlite3` file and the existing
SNT-007 store. **Start a synthetic workspace** creates one fixed synthetic case
with a timestamp and generates a private recovery code. A hash of that code
scopes all browser reads and resets. Knowing another user's case ID or opening
a second tab provides no access to their workspace. Anyone holding the recovery
code can reopen that workspace, so reviewers should keep the code out of logs,
screenshots and PRs. Losing the code means losing browser access to the workspace.
The public demo uses anonymous sessions, with no account sign-in or automated
expiry. Use only the built-in synthetic marker during the review window.

**Reset my synthetic workspace** clears only the current workspace's operational
records and this browser's unconfirmed batch draft. The old recovery code then
fails to reopen the removed case. Navigation and unfinished form text live in
the Streamlit session and can be lost on reconnect. The saved marker and its
timestamp can be recovered with the code after reconnecting to the same database.
The six business screens still show temporary example responses. The marker
supplies no controller input, verification outcome, or model prediction.

The browser exposes no benchmark write or delete controls. An operator may seed
an incomplete synthetic run in a separate workspace to check that it survives
restarts and user resets. There are no measured performance values in this run.
The shared reset service also preserves runs in the workspace being reset.

## Deploy from the reviewed checkout

Use [flyctl](https://fly.io/docs/flyctl/) with the approved Fly organization and
an available app name. The checked-in name is a deployment example. Always pass
your assigned name with `--app` when using a different name. Confirm the Fly
organization and billing before creating resources. Uploading via `flyctl deploy`
can use the local checkout and does not require a Git push.

```powershell
$flyApp = 'your-approved-snt009-app'
$flyOrg = 'your-fly-organization'
flyctl auth whoami
flyctl config validate --strict --config fly.toml
flyctl apps create $flyApp --org $flyOrg
flyctl volumes create sentinel_demo --app $flyApp --region sin --size 1
flyctl deploy --app $flyApp --ha=false --remote-only --ignorefile .dockerignore
flyctl status --app $flyApp
flyctl volumes list --app $flyApp
Invoke-WebRequest -Uri "https://$flyApp.fly.dev/_stcore/health"
```

Use the app and volume creation commands only on first setup. For later deploys,
reuse the same app and attached volume. Confirm the status lists exactly one
Machine, the health request returns HTTP 200, and the browser can render Overview.
The HTTP check establishes Streamlit readiness. The browser steps below verify
access and storage behaviour.

## Hosted acceptance procedure

1. The implementer records the app URL, deployment ID and attached volume ID.
   On a different device, `sanurajv23` opens the URL and confirms Overview and
   the **Demo storage check** panel render. Record the actual observation and
   date in the PR.
2. Start independent workspaces A and B in separate browser sessions or devices.
   Keep both recovery codes private. Record both saved UTC marker timestamps in
   the evidence. Seed an operator-only marker with
   `flyctl ssh console --app $flyApp -C "python -m sentinel.demo_workspace seed-canary"`.
3. Restart the Machine, open fresh sessions, and reopen A and B with their codes.
   Confirm the timestamps match. Repeat this check after running `flyctl deploy`
   again. Record the before/after deployment and volume IDs and confirm the
   same volume stayed attached.
4. From A, reset A and try reopening it with the old code. Confirm it fails.
   Reopen B and confirm its marker still has its original timestamp. Run
   `flyctl ssh console --app $flyApp -C "python -m sentinel.demo_workspace read-canary"`
   and compare the saved canary timestamp with the seed output.

## Local verification

On Windows with Python 3.13.18, `python -m pytest` passed all 23 tests. This
includes browser-session simulation for recovery, clearing the current draft,
and protecting a benchmark stored even in the workspace being reset.
`python -m compileall -q app.py sentinel tests` and `git diff --check` passed.
The Fly TOML parsed locally, and its mount, port and health URL were checked
against the Dockerfile and app launch command.

Headless Edge opened the shell over loopback in two independent browser
sessions. Both saved timestamps matched after restarting the Streamlit process
against the same SQLite directory. The test rejected an unknown code and the
code for the reset workspace. The second workspace and the operator's synthetic
benchmark canary retained their original timestamps.

The local Docker Linux engine failed to start, so the container build and
startup were unverified. Fly CLI validation and deployment require an account
sign-in. The local checks establish process-restart behaviour, while Fly volume
persistence and different-device access still need hosted evidence.

Keep SNT-009 open until the team records the live URL, different-device access,
restart and redeploy evidence, reset isolation, and benchmark preservation.
Codex assisted with the configuration, synthetic probe, tests, and runbook.
