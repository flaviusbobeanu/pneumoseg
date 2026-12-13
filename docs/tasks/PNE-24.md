# PNE-24 · CI in GitHub Actions: lint, types, tests and main branch protection

- Linear: https://linear.app/pneumotorax/issue/PNE-24/ci-in-github-actions-lint-types-tests-and-main-branch-protection
- Milestone: M1 · Live walking skeleton
- Labels: infra, Pair
- Branch: `flaviusbobeanu/pne-24-ci-in-github-actions-lint-types-tests`

**Why:** CI checks every push and pull request on a clean machine. If it passes there,
the project works for anyone who clones it.

**What to do:**

1. `.github/workflows/ci.yml` installs the project with `uv` and runs ruff, mypy and pytest.
2. It runs on every pull request and every push to `main`.
3. Protect `main`: no direct pushes, merge only with green CI.
4. CI badge in the README.

**Done when:**

- [ ] A PR with an intentionally failing test is blocked (red X)
- [ ] A clean PR gets a green check and can be merged
- [ ] You can explain every step in the YAML file
