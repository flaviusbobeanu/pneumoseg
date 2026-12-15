# PNE-26 · Automatic deploy (CD): arm64 images, GHCR and server update on every merge

- Linear: https://linear.app/pneumotorax/issue/PNE-26/automatic-deploy-cd-arm64-images-ghcr-and-server-update-on-every-merge
- Milestone: M1 · Live walking skeleton
- Labels: infra, Pair
- Branch: `flaviusbobeanu/pne-26-automatic-deploy-cd-arm64-images-ghcr`

**Why:** after this, every merge into `main` reaches the site on its own. That's
continuous delivery.

**What to do:**

1. A workflow that builds the Docker images natively on the `ubuntu-24.04-arm` runner
   (free for public repos).
2. It publishes the images to GitHub Container Registry (GHCR), tagged per version.
3. It connects to the server over SSH and runs `docker compose pull && docker compose up -d`.
4. At the end it runs a smoke test: checks that `/health` responds.
5. The SSH key and other secrets live in GitHub Secrets, never in the repo.

**Done when:**

- [ ] A small change merged into `main` shows up on the server with no manual steps
- [ ] You can roll back to the previous version by changing the image tag

**Notes:**

- The server is not ready yet (the Oracle account was lost; the replacement is being
  chosen). Until the repository variable `DEPLOY_HOST` is set, the deploy job is
  skipped and the workflow only builds, tests and publishes the image.
- Images are built for both amd64 and arm64, so the same tag runs on an x86 or ARM server.
