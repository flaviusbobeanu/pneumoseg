# CLAUDE.md

Pneumoseg: pneumothorax segmentation on chest X-ray DICOMs, with a calibrated
probability and DICOM SEG/SR outputs. Research prototype, not a medical device.

## Read first, every session

The current Linear issue is in the branch name (`.../pne-18-...` means PNE-18).
Read `docs/tasks/PNE-<n>.md` for it before starting any work. If that file is
missing, say so and ask; don't guess the task.

## Commands (run from the repo root)

- Install / update the environment: `uv sync`
- Tests: `uv run pytest -q`
- Lint: `uv run ruff check .` (auto-fix: `uv run ruff check --fix .`)
- Format: `uv run ruff format .`
- Types: `uv run mypy`
- All commit hooks on every file: `uv run pre-commit run --all-files`
- API locally: `uv run uvicorn pneumoseg.api:app --reload` (docs at http://localhost:8000/docs)
- API in Docker: `docker compose up --build`
- Add a dependency: `uv add <pkg>` (dev tool: `uv add --dev <pkg>`). Never `pip install`.

## Layout

- `src/pneumoseg/`: the Python package. `tests/`: pytest tests.
- `ml/`: notebooks and training configs. `services/`: Dockerfiles (API code is `src/pneumoseg/api.py`). `web/`: site. `infra/`: deploy.
- `docs/adr/`: decisions. `docs/tasks/`: one file per issue.

## Rules

- One Linear issue = one branch = one pull request. Nothing goes directly to `main`.
- Commit or push only when the user asks.
- Never read, list, copy or commit anything under `data/raw/`. Patient images stay out
  of the conversation and out of git (`.dcm` files are blocked by pre-commit too).
- AI results never modify the original pixels. Masks, scores and overlays are new
  objects (arrays, DICOM SEG/SR); the source DICOM is read-only.
- Never weaken a check to make it pass: no deleting tests, no `# type: ignore` or
  `# noqa` without asking first and a comment saying why.

## Learning contract

Issues labeled **I write**: the user writes and commits the code; Claude explains,
drafts and reviews.

These modules are always written by the user, whatever the issue label:

- `src/pneumoseg/io/`
- `src/pneumoseg/preprocess/`
- `src/pneumoseg/data/split.py`
- `src/pneumoseg/models/unet.py`
- `src/pneumoseg/train/loop.py`
- `src/pneumoseg/eval/`
- `src/pneumoseg/calibration/`

In them, Claude does not write the implementation. It explains the idea, asks
questions that lead to the answer, points to docs or papers, writes or suggests
tests, and reviews the user's code. Small examples on toy data outside these files
are fine.
