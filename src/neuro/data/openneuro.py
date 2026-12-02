"""OpenNeuro backend: BIDS datasets with versioned snapshots."""

from pathlib import Path

from neuro.data.spec import DatasetSpec


def download(spec: DatasetSpec, target: Path) -> None:
    # openneuro-py always fetches the top-level BIDS metadata
    # (dataset_description.json, participants.tsv, README, ...) alongside
    # `include`, so a partial download is still a valid BIDS dataset.
    import openneuro

    openneuro.download(
        dataset=spec.id,
        tag=spec.version,
        target_dir=target,
        include=list(spec.include) or None,
        exclude=list(spec.exclude) or None,
    )
