# PNE-23 · Design doc v0 and C4 diagram

- Linear: https://linear.app/pneumotorax/issue/PNE-23/design-doc-v0-and-c4-diagram
- Milestone: M1 · Live walking skeleton
- Labels: docs, I write
- Branch: `flaviusbobeanu/pne-23-design-doc-v0-and-c4-diagram`

**Why:** the design doc explains how you're building the system and which alternatives
you rejected. It's excellent material for system design interviews.

**What to do (3–6 pages, in `docs/design_doc.md`):**

1. Context and scope.
2. Goals and non-goals.
3. The design: the components (demo UI, API, worker, Orthanc, OHIF, Caddy) and how
   data flows between them.
4. Alternatives considered (why not Streamlit, why not TorchServe, why not Kaggle as
   a server).
5. Security, privacy, observability.
6. A C4 diagram at the context and container levels.

**Done when:**

- [ ] Design doc v0 and the diagram are in the repo
- [ ] Claude has critiqued it and you've responded to the critique
