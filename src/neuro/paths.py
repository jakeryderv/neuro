"""Where things live on disk.

Everything hangs off one root so the same relative layout works on a laptop,
on a pod, and as object keys in R2:

    data/raw/<source>/<id>/<version>/   re-downloadable; never pushed to R2
    data/derived/...                    things we computed and want to keep
    runs/<project>/<run_id>/            one directory per script execution
"""

import os
from pathlib import Path


def root() -> Path:
    """Workspace root: $NEURO_HOME if set, otherwise the repo checkout."""
    if home := os.environ.get("NEURO_HOME"):
        return Path(home).expanduser().resolve()
    # src/neuro/paths.py -> repo root (holds for the editable install uv creates)
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    return root() / "data"


def runs_dir() -> Path:
    return root() / "runs"
