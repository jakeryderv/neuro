"""Run directories: one folder per script execution, self-describing.

    run = start_run("hello-bids", "tsnr", config=cfg)
    plt.savefig(run.dir / "tsnr.png")
    run.save_metrics({"median_tsnr": 41.2})

Every run records what is needed to reproduce it: the config, the git commit
(and whether the tree was dirty), and a hash of uv.lock.
"""

import dataclasses
import hashlib
import json
import platform
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from neuro import paths


@dataclass(frozen=True)
class Run:
    project: str
    id: str
    dir: Path

    def save_metrics(self, metrics: dict[str, Any]) -> None:
        _write_json(self.dir / "metrics.json", metrics)


def start_run(project: str, name: str, config: Any = None) -> Run:
    """Create `runs/<project>/<timestamp>-<name>/` and write its `meta.json`.

    `config` may be a dataclass instance or a dict; it is stored verbatim.
    """
    started = datetime.now(UTC)
    run_id = f"{started:%Y%m%d-%H%M%S}-{name}"
    run_dir = paths.runs_dir() / project / run_id
    run_dir.mkdir(parents=True)

    if dataclasses.is_dataclass(config) and not isinstance(config, type):
        config = dataclasses.asdict(config)

    _write_json(
        run_dir / "meta.json",
        {
            "project": project,
            "run_id": run_id,
            "started_at": started.isoformat(timespec="seconds"),
            "argv": sys.argv,
            "python": platform.python_version(),
            "git": _git_state(),
            "uv_lock_sha256": _sha256(paths.root() / "uv.lock"),
            "config": config,
        },
    )
    return Run(project=project, id=run_id, dir=run_dir)


def run_dir(project: str, run_id: str) -> Path:
    """Directory of a specific run. Reports use this to pin the run they describe."""
    path = paths.runs_dir() / project / run_id
    if not path.is_dir():
        raise FileNotFoundError(
            f"{path} not found locally; try `neuro pull runs/{project}/{run_id}`"
        )
    return path


def latest_run(project: str, name: str | None = None) -> Path:
    """Most recent run directory for a project, optionally filtered by name."""
    suffix = f"-{name}" if name else ""
    candidates = sorted(p for p in (paths.runs_dir() / project).glob(f"*{suffix}") if p.is_dir())
    if not candidates:
        raise FileNotFoundError(f"no runs found for {project!r} (name={name!r})")
    return candidates[-1]


def _git_state() -> dict[str, Any] | None:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=paths.root(), capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def _sha256(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def _write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, indent=2, default=str) + "\n")
