# Temporal SNR of one Haxby run


Temporal SNR (tSNR) is each voxel’s mean signal over time divided by its
standard deviation over time. It is a quick check of how clean a
functional run is before doing anything else with it.

**Data:** OpenNeuro `ds000105` v3.0.0, subject 1, run 1.\
**Run:** `20261202-082331-tsnr` at commit `b7078458` (uncommitted
changes).

## Result

| metric            | value               |
|-------------------|---------------------|
| n_volumes         | 121                 |
| repetition_time_s | 2.5                 |
| voxel_size_mm     | \[3.5, 3.75, 3.75\] |
| tsnr_median       | 103.8               |
| tsnr_p05          | 28.2                |
| tsnr_p95          | 182.2               |

<div id="fig-tsnr-map">

![](tsnr_files/figure-commonmark/fig-tsnr-map-output-1.png)

Figure 1: tSNR over the mean functional image, axial slices.

</div>

<div id="fig-tsnr-hist">

![](tsnr_files/figure-commonmark/fig-tsnr-hist-output-1.png)

Figure 2: Distribution of tSNR inside the brain mask.

</div>

## Reading it

Median tSNR inside the mask is about 100. It falls toward the edge of
the brain and near the ventral surface, where signal dropout and
partial-volume effects are expected.
