# hello-bids

Checks that the whole loop works: fetch a pinned public dataset, compute
something in a script, write it up. Kept as a template for new projects.

- `run.py` fetches one subject's anatomical scan and one functional run from the
  Haxby dataset (OpenNeuro `ds000105`, ~31 MB) and computes a temporal SNR map.
- [`reports/tsnr.md`](reports/tsnr.md) is the writeup, rendered from `reports/tsnr.qmd`.

```sh
uv run projects/hello-bids/run.py
uv run quarto render projects/hello-bids/reports/tsnr.qmd
```
