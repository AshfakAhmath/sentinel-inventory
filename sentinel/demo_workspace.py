"""Synthetic persistence probe for the hosted Streamlit shell (SNT-009)."""

import argparse
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import os
from pathlib import Path
import re
from secrets import token_urlsafe

from .schemas import ExceptionCase, RiskEstimate, RunResult
from .sqlite_store import SQLiteStateStore
from .storage import StoredCase

DEMO_DIR_ENV = "SENTINEL_DEMO_DATA_DIR"
DEMO_CONFIG_VERSION = "snt-009.synthetic-v1"
MARKER_ID = "synthetic-storage-marker"
CANARY_ID = "snt-009-benchmark-canary"
CANARY_WORKSPACE = "snt-009:operator-evidence"


def demo_database() -> Path | None:
    """Use a dedicated demo database in an explicitly configured directory."""
    configured_dir = os.environ.get(DEMO_DIR_ENV)
    if not configured_dir:
        return None
    directory = Path(configured_dir).resolve(strict=True)
    if not directory.is_dir():
        raise NotADirectoryError(directory)
    return directory / "sentinel-demo.sqlite3"


@dataclass(frozen=True)
class DemoWorkspace:
    db_path: Path
    access_code: str = field(repr=False)

    def _open_store(self) -> SQLiteStateStore:
        digest = sha256(self.access_code.encode("ascii")).hexdigest()
        return SQLiteStateStore(self.db_path, workspace_id=f"snt-009:demo:{digest}")

    @classmethod
    def start(cls, db_path: Path) -> "DemoWorkspace":
        workspace = cls(db_path, token_urlsafe(32))
        now = datetime.now(UTC)
        marker = ExceptionCase(
            case_id=MARKER_ID,
            sku="synthetic-sku",
            lot="synthetic-lot",
            location="synthetic-bin",
            concern="Synthetic demo storage marker",
            assessed_at=now,
            review_due_at=now + timedelta(hours=1),
            status="open",
            critical_reason=None,
            evidence=(),
            missing_fields=(),
            risk=RiskEstimate(
                probability=None, model_version=None,
                feature_version=DEMO_CONFIG_VERSION, calibration="unchecked",
                unavailable_reason="Synthetic storage probe",
            ),
        )
        with workspace._open_store() as store:
            store.save_cases((marker,), config_version=DEMO_CONFIG_VERSION, now=now)
        return workspace

    @classmethod
    def resume(cls, db_path: Path, access_code: str) -> "DemoWorkspace | None":
        if re.fullmatch(r"[A-Za-z0-9_-]{43}", access_code) is None:
            return None
        workspace = cls(db_path, access_code)
        return workspace if workspace.marker() is not None else None

    def marker(self) -> StoredCase | None:
        with self._open_store() as store:
            return store.get_case(MARKER_ID)

    def reset(self) -> None:
        with self._open_store() as store:
            store.reset_operational_state()


def require_mounted_demo_volume() -> Path:
    """Check the Linux mount table before the container opens its database."""
    db_path = demo_database()
    mounts = Path("/proc/self/mountinfo")
    if db_path is None or not mounts.is_file():
        raise SystemExit("Mount the synthetic demo volume before starting the container.")
    mounted_dirs = {line.split()[4] for line in mounts.read_text().splitlines()}
    if db_path.parent.as_posix() not in mounted_dirs:
        raise SystemExit(f"Mount a persistent volume at {db_path.parent} before startup.")
    return db_path


def _write_canary(store: SQLiteStateStore) -> None:
    store.save_experiment_run(RunResult(
        run_id=CANARY_ID,
        policy="synthetic-storage-probe",
        scenario_version=DEMO_CONFIG_VERSION,
        seed=1,
        config_version=DEMO_CONFIG_VERSION,
        model_version=None,
        synthetic=True,
        runtime_seconds=0,
        components=(),
        status="incomplete",
        failure_reason="Synthetic persistence marker. No experiment was run.",
    ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check-volume", "seed-canary", "read-canary"))
    command = parser.parse_args().command
    db_path = require_mounted_demo_volume()
    with SQLiteStateStore(db_path, workspace_id=CANARY_WORKSPACE) as store:
        if command == "check-volume":
            with store.transaction():
                version = store.storage_schema_version()
            print(f"Synthetic demo volume ready (storage schema {version}).")
            return
        if command == "seed-canary":
            _write_canary(store)
        record = store.get_experiment_run(CANARY_ID)
        if record is None:
            raise SystemExit("Synthetic benchmark canary is missing.")
        print(f"{record.run.run_id} {record.run.status} {record.metadata.created_at.isoformat()}")


if __name__ == "__main__":
    main()
