# Local development environment

This document defines the reproducible local development environment established
in [SNT-002](https://github.com/AshfakAhmath/sentinel-inventory/issues/2) for
all three team members (`AshfakAhmath`, `sanurajv23`, `kirushanth17`).

## Supported stack and pinned versions

Sentinel 2.0 keeps the approved Python and Streamlit baseline from
[PROJECT_GUIDE.md](../PROJECT_GUIDE.md):

| Component | Supported version | Source |
| --- | --- | --- |
| Python | `3.13` (`>=3.13,<3.14`) | `.python-version`, `pyproject.toml` |
| Streamlit | `1.68.0` | `requirements.txt` |
| pandas | `2.3.3` | `requirements.txt` |
| NumPy | `2.5.5` | `requirements.txt` |
| scikit-learn | `1.9.1` | `requirements.txt` |
| SciPy | `1.18.1` | `requirements.txt` |
| SQLite | Python 3.13 standard library (`sqlite3`) | Built in |
| pytest | `9.2.0` | `requirements-dev.txt` |

Do not replace this stack or add unrelated frameworks without a recorded,
justified architecture decision.

## Clean setup instructions

All three members should install into a local `.venv` using Python 3.13 and the
same pinned dependency files.

### Windows (PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

### macOS / Linux (bash or zsh)

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Optional local configuration overrides:

```bash
cp .env.example .env
```

## Standard commands

With `.venv` activated at the repository root:

- **Application launch command:**

  ```shell
  python -m streamlit run app.py
  ```

- **Test command:**

  ```shell
  python -m pytest
  ```

Using `python -m ...` ensures the active `.venv` interpreter is always used and
avoids Windows Application Control blocks on pip-generated `.exe` script shims.

Use the Workspace sidebar to open each screen. Imports includes a session-local
batch reference draft and an illustrative row error. Exceptions shows the reason
a risk estimate is unavailable. A spinner covers pending screen reads.
The read-only adapter in `sentinel/shell.py` supplies labelled temporary responses.
Replace the adapter at the `show_shell` call when the application services exist.

## Secrets and local files excluded from Git

The repository `.gitignore` excludes local virtual environments, secrets, and
runtime artifacts so they are never committed:

- Local virtual environments: `.venv`, `venv/`, `env/`
- Local environment files: `.env`, `.env.*` (except the sanitised `.env.example`)
- Streamlit secrets: `.streamlit/secrets.toml` (only non-secret `.streamlit/config.toml` is tracked)
- Local SQLite databases: `*.sqlite`, `*.sqlite3`, `*.sqlite3-wal`, `*.sqlite3-shm`
- Local/private data and run outputs: `/data/raw/`, `/data/private/`, `/data/local/`, `/data/generated/`, `/runs/`

Do not commit warehouse exports, credentials, personal identifiers, or local
database files.

## Cross-member verification checklist

Before closing SNT-002, all three members should verify on their own machines:

1. `python --version` reports `3.13.x` inside `.venv`.
2. `python -m pip install -r requirements-dev.txt` succeeds in a clean `.venv`.
3. `python -m pytest` passes with zero failures.
4. `python -m streamlit run app.py` opens Overview. Enter a draft in Imports,
   visit another screen and return to check the reference is retained.
5. `git status` remains clean with `.venv/` and any local `.env` or `.streamlit/secrets.toml` ignored.
