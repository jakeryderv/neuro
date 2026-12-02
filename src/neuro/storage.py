"""Cloudflare R2 as the remote for derived data and runs.

Local paths under the workspace root map one-to-one onto object keys:
`runs/hello-bids/20261202-...` on disk is the key `runs/hello-bids/20261202-...`
in the bucket. Push from wherever the work ran, pull wherever you want to look.

Credentials come from the environment (see .env.example).
"""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from neuro import paths


def client() -> Any:
    import boto3
    from botocore.config import Config

    account = _env("R2_ACCOUNT_ID")
    return boto3.client(
        "s3",
        endpoint_url=f"https://{account}.r2.cloudflarestorage.com",
        aws_access_key_id=_env("R2_ACCESS_KEY_ID"),
        aws_secret_access_key=_env("R2_SECRET_ACCESS_KEY"),
        region_name="auto",
        # R2 does not implement every checksum algorithm newer boto3 versions
        # send by default; only checksum when the operation requires it.
        config=Config(
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def bucket() -> str:
    return _env("R2_BUCKET")


def push(path: Path, *, s3: Any = None, bucket_name: str | None = None) -> list[str]:
    """Upload a file or directory under the workspace root. Returns keys sent.

    Objects that already exist remotely with the same size are skipped.
    """
    s3 = s3 or client()
    bucket_name = bucket_name or bucket()
    path = path.resolve()
    files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
    if not files:
        raise FileNotFoundError(f"nothing to push at {path}")

    remote = dict(_list(s3, bucket_name, _key(path)))
    sent = []
    for file in files:
        key = _key(file)
        if remote.get(key) != file.stat().st_size:
            s3.upload_file(str(file), bucket_name, key)
            sent.append(key)
    return sent


def pull(path: Path, *, s3: Any = None, bucket_name: str | None = None) -> list[Path]:
    """Download everything stored under `path`'s key. Returns files written.

    Files that already exist locally with the same size are skipped.
    """
    s3 = s3 or client()
    bucket_name = bucket_name or bucket()
    prefix = _key(path.resolve())
    written = []
    for key, size in _list(s3, bucket_name, prefix):
        # A prefix listing also matches siblings ("runs/a" matches "runs/ab/x").
        if key != prefix and not key.startswith(prefix + "/"):
            continue
        local = paths.root() / key
        if local.exists() and local.stat().st_size == size:
            continue
        local.parent.mkdir(parents=True, exist_ok=True)
        s3.download_file(bucket_name, key, str(local))
        written.append(local)
    return written


def _key(path: Path) -> str:
    try:
        return path.relative_to(paths.root()).as_posix()
    except ValueError:
        raise ValueError(f"{path} is outside the workspace root {paths.root()}") from None


def _list(s3: Any, bucket_name: str, prefix: str) -> Iterator[tuple[str, int]]:
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket=bucket_name, Prefix=prefix)
    for page in pages:
        for obj in page.get("Contents", []):
            yield obj["Key"], obj["Size"]


def _env(name: str) -> str:
    try:
        return os.environ[name]
    except KeyError:
        raise RuntimeError(f"{name} is not set; see .env.example") from None
