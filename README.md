# neuro

Workspace for learning and research in neuroscience.

## Layout

```
src/neuro/            shared, importable code
  data/               pinned dataset specs and fetch()
  runs.py             run directories (config + git state + outputs)
  storage.py          push/pull to Cloudflare R2
  paths.py            where data/ and runs/ live
projects/<slug>/      one investigation each
  README.md           brief overview, links to reports
  *.py                scripts that do the computing
  reports/*.qmd       Quarto writeups, rendered to .md beside them
notes/                learning notes
tests/                tests for src/neuro
data/  runs/          local only (gitignored); mirrored to R2 by key
```

## Conventions

- **Scripts compute, reports explain.** Anything slow or remote runs as a script
  that writes to a run directory. A report (`reports/*.qmd`) loads those outputs,
  plots them and carries the prose. Its code stays light enough to render
  anywhere.
- **Reports pin their run.** A report names one run ID via `run_dir()`, so it
  never changes unless you change it. Commit the rendered `.md` and its
  `_files/` folder so it reads on GitHub; HTML and PDF renders are gitignored.
- **Interactive viewing uses the right tool for the data** (nilearn's
  `view_img`, napari, MNE viewers), not a notebook convention.
- **Code starts in a project.** Move it into `src/neuro/` when a second project
  needs it. The data layer is the exception, since every project uses it.
- **Datasets are pinned.** A `DatasetSpec` names a source, an ID and a version.
  Raw data lands in `data/raw/<source>/<id>/<version>/` and is never pushed to
  R2, because it can always be fetched again.
- **Every run is self-describing.** `start_run()` creates
  `runs/<project>/<UTC timestamp>-<name>/` with a `meta.json` holding the config,
  git commit, dirty flag and `uv.lock` hash. Commit before runs you care about.
- **One layout everywhere.** `runs/x/y` on disk is the key `runs/x/y` in R2, so
  the same paths work on the laptop and on a pod.

## Everyday commands

```sh
uv sync                                         # dev + docs + fmri groups
uv run projects/hello-bids/run.py               # run a script
uv run quarto render projects/hello-bids/reports/tsnr.qmd   # .md + .html
uv run quarto preview projects/hello-bids/reports/tsnr.qmd  # live preview
uv run pytest && uv run ruff check . && uv run ty check
```

## Remote storage (R2)

Create a bucket and an R2 API token with object read/write access, then copy
`.env.example` to `.env` and fill it in.

```sh
export UV_ENV_FILE=.env
uv run neuro push runs/hello-bids     # after working on a pod
uv run neuro pull runs/hello-bids     # back on the laptop
```

Files already present on the other side with the same size are skipped.

## Starting a project

Copy the shape of `projects/hello-bids/`: a short README, a script that calls
`fetch()` and `start_run()`, and a report that loads a run with `run_dir()`.

## Adding a dataset source

Write a function `download(spec, target_dir)` that delegates to the repository's
own client, and register it in `BACKENDS` in `src/neuro/data/__init__.py`.

## Adding a domain

Add a dependency group (`uv add --group eeg mne mne-bids`). Add it to
`default-groups` in `pyproject.toml` only if it is light enough to always install.
