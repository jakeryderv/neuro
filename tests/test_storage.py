import boto3
import pytest
from moto import mock_aws

from neuro import storage

BUCKET = "test-bucket"


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("NEURO_HOME", str(tmp_path))
    return tmp_path


@pytest.fixture
def s3():
    with mock_aws():
        client = boto3.client("s3", region_name="us-east-1")
        client.create_bucket(Bucket=BUCKET)
        yield client


def _keys(s3):
    return sorted(o["Key"] for o in s3.list_objects_v2(Bucket=BUCKET).get("Contents", []))


def test_push_maps_local_paths_to_keys_and_skips_unchanged(workspace, s3):
    run = workspace / "runs" / "proj" / "r1"
    (run / "figs").mkdir(parents=True)
    (run / "meta.json").write_text("{}")
    (run / "figs" / "a.png").write_text("png")

    sent = storage.push(run, s3=s3, bucket_name=BUCKET)

    assert sorted(sent) == ["runs/proj/r1/figs/a.png", "runs/proj/r1/meta.json"]
    assert _keys(s3) == sorted(sent)
    assert storage.push(run, s3=s3, bucket_name=BUCKET) == []

    (run / "meta.json").write_text('{"changed": true}')
    assert storage.push(run, s3=s3, bucket_name=BUCKET) == ["runs/proj/r1/meta.json"]


def test_pull_restores_files_and_ignores_sibling_prefixes(workspace, s3):
    s3.put_object(Bucket=BUCKET, Key="runs/proj/r1/meta.json", Body=b"{}")
    s3.put_object(Bucket=BUCKET, Key="runs/proj/r10/meta.json", Body=b"{}")

    written = storage.pull(workspace / "runs" / "proj" / "r1", s3=s3, bucket_name=BUCKET)

    assert written == [workspace / "runs" / "proj" / "r1" / "meta.json"]
    assert not (workspace / "runs" / "proj" / "r10").exists()
    assert storage.pull(workspace / "runs" / "proj" / "r1", s3=s3, bucket_name=BUCKET) == []


def test_push_rejects_paths_outside_workspace(workspace, s3, tmp_path_factory):
    outside = tmp_path_factory.mktemp("elsewhere") / "x.txt"
    outside.write_text("x")
    with pytest.raises(ValueError, match="outside the workspace"):
        storage.push(outside, s3=s3, bucket_name=BUCKET)
