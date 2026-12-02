from dataclasses import dataclass
from pathlib import Path

from neuro import paths


@dataclass(frozen=True)
class DatasetSpec:
    """A pinned reference to (part of) a public dataset.

    `version` is required on purpose: an unpinned dataset is not reproducible.
    `include` / `exclude` are glob patterns relative to the dataset root; an
    empty `include` means the whole dataset.
    """

    source: str
    id: str
    version: str
    include: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()

    @property
    def local_dir(self) -> Path:
        return paths.data_dir() / "raw" / self.source / self.id / self.version
