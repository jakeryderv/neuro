"""Temporal SNR of one fMRI run: fetch -> compute -> write a run directory.

uv run projects/hello-bids/run.py
"""

from dataclasses import dataclass, field

import numpy as np
from bids import BIDSLayout
from nilearn import image, masking, plotting

from neuro.data import DatasetSpec, fetch
from neuro.runs import start_run

PROJECT = "hello-bids"


@dataclass(frozen=True)
class Config:
    subject: str = "1"
    task: str = "objectviewing"
    run: int = 1
    dataset: DatasetSpec = field(
        default_factory=lambda: DatasetSpec(
            source="openneuro",
            id="ds000105",  # Haxby et al. 2001, visual object recognition
            version="3.0.0",
            include=(
                "sub-1/anat/*",
                "sub-1/func/sub-1_task-objectviewing_run-01_*",
                "task-objectviewing_bold.json",
            ),
        )
    )


def main(cfg: Config = Config()) -> None:
    root = fetch(cfg.dataset)
    layout = BIDSLayout(root)
    query = {"subject": cfg.subject, "extension": ".nii.gz"}
    (bold,) = layout.get(task=cfg.task, run=cfg.run, suffix="bold", **query)
    (t1w,) = layout.get(suffix="T1w", **query)

    run = start_run(PROJECT, "tsnr", config=cfg)

    img = image.load_img(bold.path)
    mean = image.mean_img(img, copy_header=True)
    mask = masking.compute_epi_mask(img)
    # tSNR = temporal mean / temporal std, per voxel
    tsnr = image.math_img(
        "np.where(m > 0, img.mean(-1) / (img.std(-1) + 1e-6), 0)", img=img, m=mask
    )

    mean.to_filename(run.dir / "mean_bold.nii.gz")
    tsnr.to_filename(run.dir / "tsnr.nii.gz")

    plotting.plot_anat(t1w.path, title="T1w", output_file=run.dir / "t1w.png")
    plotting.plot_epi(mean, title="mean BOLD", output_file=run.dir / "mean_bold.png")
    plotting.plot_stat_map(
        tsnr, bg_img=mean, title="tSNR", cmap="viridis", output_file=run.dir / "tsnr.png"
    )

    in_mask = masking.apply_mask(tsnr, mask)
    run.save_metrics(
        {
            "n_volumes": img.shape[-1],
            "repetition_time_s": bold.get_metadata().get("RepetitionTime"),
            "voxel_size_mm": [float(z) for z in img.header.get_zooms()[:3]],
            "tsnr_median": float(np.median(in_mask)),
            "tsnr_p05": float(np.percentile(in_mask, 5)),
            "tsnr_p95": float(np.percentile(in_mask, 95)),
        }
    )
    print(f"run written to {run.dir}")


if __name__ == "__main__":
    main()
