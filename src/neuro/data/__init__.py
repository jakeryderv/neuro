"""Dataset access: pinned specs in, local paths out.

    spec = DatasetSpec("openneuro", "ds000105", "3.0.0", include=("sub-1/anat/*",))
    path = fetch(spec)   # data/raw/openneuro/ds000105/3.0.0/

Downloading is delegated to each repository's own client. From the returned
path onward, use the domain tools directly (pybids, nilearn, mne-bids, ...).
"""

import json
from collections.abc import Callable
from pathlib import Path

from neuro.data import openneuro
from neuro.data.spec import DatasetSpec

__all__ = ["DatasetSpec", "fetch"]

Backend = Callable[[DatasetSpec, Path], None]

BACKENDS: dict[str, Backend] = {
    "openneuro": openneuro.download,
}

_MARKER = ".neuro-fetched.json"


def fetch(spec: DatasetSpec, *, force: bool = False) -> Path:
    """Ensure the files described by `spec` are on local disk; return their root.

    Completed fetches are recorded in a marker file inside the dataset
    directory, so repeat calls are instant and work offline. Pass `force=True`
    to hand control back to the backend (which re-verifies and resumes).
    """
    try:
        backend = BACKENDS[spec.source]
    except KeyError:
        raise ValueError(
            f"unknown dataset source {spec.source!r}; known: {sorted(BACKENDS)}"
        ) from None

    target = spec.local_dir
    marker = target / _MARKER
    request = {"include": sorted(spec.include), "exclude": sorted(spec.exclude)}
    done: list[dict] = json.loads(marker.read_text()) if marker.exists() else []

    if force or request not in done:
        target.mkdir(parents=True, exist_ok=True)
        backend(spec, target)
        if request not in done:
            done.append(request)
            marker.write_text(json.dumps(done, indent=2))
    return target
