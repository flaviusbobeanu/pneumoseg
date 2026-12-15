# PNE-21 · Minimal FastAPI API: /health and /predict with a fake model

- Linear: https://linear.app/pneumotorax/issue/PNE-21/minimal-fastapi-api-health-and-predict-with-a-fake-model
- Milestone: M1 · Live walking skeleton
- Labels: backend, Pair
- Branch: `flaviusbobeanu/pne-21-minimal-fastapi-api-health-and-predict`

**Why:** the API is the door through which the site talks to the model. It goes on the
server in the first week, with a fake model.

**What to do:**

1. A FastAPI app with `/health` (returns "ok") and `/predict` (uses the fake model).
2. A `Dockerfile` that also builds the image for ARM (the Oracle server is ARM).
3. A `docker-compose.yml` that starts the API locally.
4. One test per endpoint.

**Done when:**

- [x] `docker compose up` starts the API locally
- [x] `http://localhost:8000/health` returns "ok"
- [x] You can explain every line of the Dockerfile
