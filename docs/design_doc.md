# Pneumoseg — Design doc v0

> Status: **draft v0**, 2026-12-15. Owner: Flavius.
> Drafted with Claude from SPEC.md v0, ADR-001 and the Linear roadmap.
> To do before merging: rewrite in your own words, answer the open questions (§9),
> and respond to Claude's critique (PNE-23).
>
> Pneumoseg is a research prototype, **not a medical device**.

## 1. Context and scope

Pneumoseg segments possible pneumothorax on adult frontal chest X-rays stored as
DICOM, and reports a calibrated probability that a pneumothorax is present
(SPEC.md §1). It is a portfolio project: the users are reviewers who give it about
two minutes, and the expected load is one visitor at a time (SPEC.md §2).

This document covers **how the system is built and deployed**: the parts, how
data moves between them, and why. How the model is trained and evaluated is
covered by the ADRs (ADR-001 dataset, ADR-002 nnU-Net baseline, ADR-003/004
calibration, ADR-008 split).

## 2. Goals and non-goals

**Goals**

1. A public demo that shows a mask overlay and a calibrated probability on
   preloaded public cases in under 3 seconds (SPEC.md §7.6).
2. Standard outputs: the mask as DICOM SEG and the score as DICOM SR, which open
   in a standard viewer (OHIF).
3. The original DICOM is never modified. All AI output is a new object.
4. Runs for free: one Oracle Cloud ARM VM, GitHub (Pages, Actions, GHCR) and free
   GPU time on Kaggle for training (SPEC.md §6.6).
5. Every change reaches production through CI and CD. The server can be rebuilt
   from a script (PNE-52).

**Non-goals (v0)**

1. Clinical use, diagnosis, or any claim of medical performance.
2. Public image upload or user accounts (SPEC.md §3.1).
3. High availability or scale. One VM, one visitor at a time, downtime is acceptable.
4. GPU at inference time.
5. Other findings, CT or MRI.

## 3. Overview

There are three separate worlds, and data only moves between them in one direction:

1. **Offline (Kaggle + laptop):** train, evaluate and calibrate the model. The
   output is a model file (ONNX) and the calibration parameters.
2. **Static (GitHub Pages / static host):** the landing page and the demo page.
   It keeps working when the server is down.
3. **Server (Oracle ARM VM):** the API, the job worker, Orthanc and OHIF, behind
   Caddy. Used to compute results and to open them in a real DICOM viewer.

## 4. C4 level 1: system context

```mermaid
flowchart TB
    visitor["Visitor<br/>(recruiter, engineer, friend)"]
    dev["Developer<br/>(Flavius)"]

    subgraph pneumoseg["Pneumoseg"]
        system["Pneumoseg system<br/>segments pneumothorax, reports a calibrated probability,<br/>exports DICOM SEG/SR"]
    end

    github["GitHub<br/>code, CI/CD, Pages, container registry"]
    kaggle["Kaggle<br/>SIIM-ACR data, free GPUs for training"]

    visitor -- "views cases and results (HTTPS)" --> system
    dev -- "pushes code, opens PRs" --> github
    github -- "builds and deploys" --> system
    dev -- "trains and evaluates models" --> kaggle
    kaggle -- "model file (ONNX) + calibration" --> system
```

## 5. C4 level 2: containers

```mermaid
flowchart TB
    visitor["Visitor's browser"]

    subgraph static["Static hosting (no server)"]
        landing["Landing page<br/>HTML/CSS · GitHub Pages"]
        demo["Demo UI<br/>static JS, preloaded cases,<br/>onnxruntime-web for 'Run live'"]
    end

    subgraph vm["Oracle Cloud ARM VM (Docker Compose)"]
        caddy["Caddy<br/>HTTPS, reverse proxy,<br/>the only open ports: 80/443"]
        api["API<br/>FastAPI · Python"]
        redis[("Redis<br/>job queue")]
        worker["Worker<br/>RQ + ONNX Runtime (CPU)"]
        orthanc[("Orthanc<br/>DICOM store, DICOMweb")]
        ohif["OHIF viewer<br/>static web app"]
    end

    ghcr["GHCR<br/>container images (arm64)"]

    visitor --> landing
    visitor --> demo
    visitor -- "HTTPS" --> caddy
    caddy -- "/api" --> api
    caddy -- "/viewer" --> ohif
    caddy -- "/dicom-web (read-only)" --> orthanc
    api -- "enqueue job" --> redis
    worker -- "take job" --> redis
    worker -- "read source DICOM,<br/>store SEG + SR" --> orthanc
    api -- "job status" --> redis
    ghcr -. "docker pull on deploy" .-> vm
```

| Container | What it does | Technology | Exposed to the internet |
|---|---|---|---|
| Landing page | Explains the project, links to the code | Static HTML/CSS, GitHub Pages | Yes |
| Demo UI | Shows preloaded cases with precomputed results; "Run live" runs the model in the browser | Static JS, onnxruntime-web, int8 ONNX | Yes |
| Caddy | Single entry point: TLS certificates, routing, request size limits | Caddy | Yes (80/443 only) |
| API | `/health`; accepts jobs, reports job status | FastAPI | Through Caddy only |
| Redis | Queue of jobs waiting to run | Redis | No |
| Worker | Runs the model on one study, writes SEG and SR | RQ, ONNX Runtime, highdicom | No |
| Orthanc | Stores source studies and AI outputs; serves DICOMweb | Orthanc | Only read-only DICOMweb routes, through Caddy |
| OHIF | Shows the X-ray with the SEG overlay | OHIF static build | Through Caddy |

## 6. Data flows

### 6.1 Visitor opens a preloaded case (the common path)

1. The browser loads the demo UI from the static host.
2. The page shows the case with its **precomputed** mask and probability. Nothing
   is computed, so it meets the 3-second target even if the server is down.
3. Optional "Run live": the browser downloads the int8 ONNX model once and runs it
   locally. No image leaves the visitor's machine. If that fails (old browser, no
   threads), the page says so and keeps the precomputed result (SPEC.md §5).
4. Optional "Open in viewer": a link opens OHIF on the server, which fetches the
   study and its SEG from Orthanc via read-only DICOMweb.

### 6.2 Computing results for a case (the developer's path)

1. The developer adds a public, anonymized SIIM-ACR study to Orthanc.
2. A request to the API creates a job: `queued → running → done | failed`
   (state machine, PNE-45). The API answers immediately with a job ID.
3. The worker takes the job, reads the source pixels (read-only), runs the model,
   calibrates the score and builds a **new** DICOM SEG and SR that reference the
   source by UID.
4. The worker stores SEG and SR in Orthanc and marks the job done. The demo's
   precomputed files are exported from the same results.

The job queue keeps the API fast and stable: a 3-second inference never blocks a
web request, and if the worker crashes the job is marked failed and the API
keeps answering.

### 6.3 Code to production

1. PR → CI (ruff, mypy, pytest) must be green before merging (PNE-24).
2. Merge to `main` → GitHub Actions builds arm64 images and pushes them to GHCR
   (PNE-26).
3. The server pulls the new images and restarts with `docker compose up -d`.
   `/health` tells you whether the new version is up.
4. Changes to `web/` are published to Pages by their own workflow (PNE-22).

## 7. Alternatives considered

**Streamlit instead of a separate UI and API.** Fastest way to get a demo, but it
puts the UI and the model in one Python process, so a slow inference freezes the
page. It has no DICOM viewer and no way to show a DICOM SEG, and free Streamlit
hosting puts apps to sleep. It would also hide the part this project should
show: an API contract, a job queue and standard DICOM outputs. Rejected.

**TorchServe for model serving.** Built for serving many PyTorch models at high
load, with a Java runtime and its own model archive format. That is far more
than one small model on a 1-visitor CPU VM needs. Its GitHub repository has also
been archived since 2025, with no more bug fixes or security patches. An ONNX model with ONNX Runtime inside our own worker is
lighter, runs on ARM, and the same file also runs in the browser. Rejected.

**Kaggle as the inference server.** Kaggle gives free GPUs, but a notebook is not
a server: no stable public endpoint, sessions stop after hours of use, and its
terms are for competitions and research notebooks, not hosting an app.
Kaggle is used for training only. Rejected.

**Server-side inference only (no in-browser model).** Simpler, but the demo
would die whenever the VM is down or slow. Precomputed results plus in-browser
inference keep the demo alive without the server (SPEC.md §5).

**Nginx instead of Caddy.** Both work. Caddy gets and renews HTTPS certificates
by itself with a few lines of config; with Nginx that is an extra tool (certbot)
and a cron job. Chosen: Caddy.

**Plain files instead of Orthanc.** Saving SEG files to disk is simpler, but OHIF
needs a DICOMweb server to load studies, and Orthanc gives that for free along
with a real DICOM store. Chosen: Orthanc, kept internal.

## 8. Security, privacy and observability

**Security**

- Only Caddy is reachable from the internet (ports 80/443). Redis, the worker
  and Orthanc's admin and write routes are on the internal Docker network only.
- Caddy forwards only `GET` DICOMweb routes to Orthanc. Nobody outside can store
  or delete studies (PNE-46).
- Containers run as non-root users. SSH is key-only, with automatic security
  updates and `pip-audit` in CI (PNE-53).
- The API limits upload size (50 MB) and rejects non-DICOM input with a 4xx error.
- Secrets (deploy SSH key, registry token) live in GitHub Actions secrets, never
  in the repo.

**Privacy**

- Public pages only use public, anonymized SIIM-ACR cases. No uploads (SPEC.md §3.1).
- CheXlocalize images never leave the laptop. Only aggregate metrics are
  published (ADR-001).
- `data/` and `*.dcm` are blocked from git (pre-commit) and from Docker images
  (`.dockerignore`).
- "Run live" runs in the browser, so the image never reaches the server.
- No cookies, analytics or third-party scripts on the static pages.

**Observability**

- `/health` on the API, used by Docker's `HEALTHCHECK` and by an external free
  uptime check.
- Logs to stdout (read with `docker compose logs`), one line per request with
  method, path, status and latency, and never request bodies or pixel data.
- Every job keeps its state and error message, so a failed job can be explained.
- Later (PNE-51/52): a performance gate in CI, basic metrics and backups.

## 9. Open questions

1. **Does the public demo call the server at all?** SPEC.md §5 says the public
   demo does not call the API: precomputed results plus in-browser inference.
   The roadmap puts the API, worker, Orthanc and OHIF on the server (PNE-45/46).
   Proposal: the public demo stays static; the server only hosts OHIF for
   "Open in viewer" and the developer's job API. If so, should `/api` be
   public at all, or only reachable over SSH?
2. **Where does the demo UI live?** SPEC.md §5 needs COOP/COEP headers for
   multi-threaded WASM, which GitHub Pages cannot set. Netlify or Cloudflare Pages
   for the demo, or serve it from Caddy on the VM?
3. **Where is the model file stored?** Inside the worker image (simple, bigger
   image) or as a GitHub Release asset downloaded at start-up?
4. **Do we need Redis + RQ for one visitor?** A background task in FastAPI would
   work at this load. The queue is kept because it survives API restarts and
   because a hand-written state machine is a learning goal (PNE-45).
