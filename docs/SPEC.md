# Pneumoseg — Specification v0

> Status: v0 draft, 2026-12-10. Owner: Flavius.
> Pneumoseg is a personal research and portfolio project. **It is not a medical device and does not diagnose.**

## 1. Goal

A web demo that takes a chest X-ray in DICOM format, segments a possible
pneumothorax, highlights it on the image, and gives a calibrated probability
that a pneumothorax is present.

## 2. Users

| User | What they want | Time they give |
|------|----------------|----------------|
| Recruiters and engineers reviewing my CV | See that the app works and that the engineering is solid | ~2 minutes |
| Friends and classmates | Click through a case and understand what the model shows | a few minutes |

Not a product for patients, clinicians or hospitals.

**Assumption:** expected load is 1 concurrent user.

## 3. Inputs

### 3.1 Demo inputs (public)
- A fixed set of preloaded, anonymized SIIM-ACR cases.
- Visitors can pick a case. **Visitors cannot upload images.**
  Reason: a public upload could receive non-anonymized patient data or illegal
  content, which I would then be responsible for.

### 3.2 Model inputs (internal contract)
- Adult chest X-ray, frontal view (PA or AP).
- DICOM, modality CR or DX (SIIM files stored as Secondary Capture are also accepted).
- One image per request.
- Anything else is rejected with a clear error message.

Used for the preloaded cases, tests, and local evaluation on CheXlocalize.

## 4. Outputs

For each case the user sees:
1. **Mask overlay** showing where the model thinks the pneumothorax is.
2. **Calibrated probability** that a pneumothorax is present (e.g. `0.82`).
3. **Yes/no flag** at a fixed operating point.
4. **Downloadable DICOM SEG** file for the mask.

### 4.1 Operating point
The threshold that gives **≥ 90% sensitivity on the validation split**.
It is chosen on validation data only, never on the test split.
The exact value is recorded in the model card.

## 5. Demo behaviour

- Each preloaded case shows **precomputed** results instantly.
- A **"Run live"** button runs the model **in the visitor's browser**
  (onnxruntime-web, int8-quantized ONNX model). No inference server.
- The demo page is hosted on a free static host that can set COOP/COEP headers
  (Netlify or Cloudflare Pages), so WASM multi-threading works.
  The landing page can stay on GitHub Pages.
- If live inference fails (old browser, no WebGPU/threads, error), the page says
  so and keeps the precomputed result.
- A disclaimer ("research demo, not for diagnosis") is shown on every page.
- The FastAPI backend is still built, tested and used locally
  (precomputing results, local evaluation), but the public demo does not call it.

## 6. Non-goals (v0)

1. Not a medical device. No diagnosis, no clinical use.
2. No image upload and no user accounts.
3. Only pneumothorax, only 2D chest X-rays. No other diseases, no CT or MRI (MRI is a later version).
4. No GPU needed at inference time.
5. No CheXlocalize images anywhere public (demo, README, repo). Only aggregate metrics, because of its license.
6. No paid services, no paid APIs, no LLM calls in the app. Zero budget.

## 7. Acceptance criteria

Measured on the SIIM-ACR **test** split (patient-level split, ADR-008), unless stated otherwise.

**Model**
1. Detection AUROC ≥ 0.85.
2. At the operating point: sensitivity ≥ 90%; specificity reported.
3. Calibration: ECE ≤ 0.05 after calibration.
4. Segmentation: mean Dice on positive images within 0.05 of the nnU-Net v2 baseline.
5. External test on CheXlocalize (run locally): AUROC and Dice reported, no target.

**Engineering**
6. A preloaded case shows its results in < 3 s.
7. Live inference: p95 < 5 s on a mid-range laptop, model already downloaded.
8. First model download < 10 s on a normal home connection.
9. The DICOM SEG output opens and renders correctly in OHIF.
10. CI (tests + lint) passes on every push.

## 8. Risks

| Risk | Mitigation |
|------|------------|
| In-browser inference too slow on some devices | Precomputed results always shown; benchmark spike before committing to model size (512 vs 384) |
| Model too large to download quickly | int8 quantization; smaller encoder if needed |
| Shortcut learning (chest drains, burned-in markers) | Check on CheXlocalize and chest-drain labels; report in model card |
| Free host changes its terms | Static site is easy to move between hosts |
| CheXlocalize license breach | Data stays local; only aggregate metrics are published |

## 9. Definition of Done (v0)

- All acceptance criteria in section 7 are met, or a miss is explained in the model card.
- Public demo URL works with all preloaded cases and the "Run live" button.
- README with demo link, screenshots (SIIM only), metrics, and disclaimer.
- Model card: data, split, metrics, operating point, calibration, known limits.
