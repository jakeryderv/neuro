import json
from dataclasses import dataclass

import pytest

from neuro import data, runs
from neuro.data import DatasetSpec, fetch


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("NEURO_HOME", str(tmp_path))
    return tmp_path


def test_start_run_records_config_and_is_found_by_latest_run(workspace):
    @dataclass(frozen=True)
    class Config:
        dataset: DatasetSpec
        alpha: float = 0.5

    run = runs.start_run("proj", "fit", config=Config(DatasetSpec("openneuro", "ds1", "1.0.0")))
    run.save_metrics({"score": 1.0})

    meta = json.loads((run.dir / "meta.json").read_text())
    assert meta["config"]["alpha"] == 0.5
    assert meta["config"]["dataset"]["id"] == "ds1"
    assert run.dir.parent == workspace / "runs" / "proj"
    assert runs.latest_run("proj", "fit") == run.dir
    assert runs.run_dir("proj", run.id) == run.dir
    with pytest.raises(FileNotFoundError, match="neuro pull"):
        runs.run_dir("proj", "missing")
    with pytest.raises(FileNotFoundError):
        runs.latest_run("proj", "other")


def test_fetch_calls_backend_once_per_distinct_request(monkeypatch):
    calls = []
    monkeypatch.setitem(data.BACKENDS, "fake", lambda spec, target: calls.append(spec))

    whole = DatasetSpec("fake", "ds1", "1.0.0")
    subset = DatasetSpec("fake", "ds1", "1.0.0", include=("sub-1/*",))

    assert fetch(whole) == whole.local_dir
    fetch(whole)
    fetch(subset)
    fetch(subset, force=True)

    assert calls == [whole, subset, subset]


def test_fetch_does_not_mark_failed_downloads_as_done(monkeypatch):
    def boom(spec, target):
        raise RuntimeError("network")

    monkeypatch.setitem(data.BACKENDS, "fake", boom)
    spec = DatasetSpec("fake", "ds1", "1.0.0")
    for _ in range(2):
        with pytest.raises(RuntimeError):
            fetch(spec)


def test_fetch_rejects_unknown_source():
    with pytest.raises(ValueError, match="unknown dataset source"):
        fetch(DatasetSpec("nope", "x", "1"))
