# PNE-18 · Write CLAUDE.md and the Claude Code rules

- Linear: https://linear.app/pneumotorax/issue/PNE-18/write-claudemd-and-the-claude-code-rules
- Milestone: M1 · Live walking skeleton
- Labels: docs, I write
- Branch: `pne-18-write-claudemd-and-the-claude-code`

**Why:** CLAUDE.md tells Claude what it can't figure out from the repo on its own: the
commands, the rules and which modules you write by hand.

**What to do:**

1. Commands: how to run the tests, lint and type checks.
2. Rules: never read or commit anything from `data/raw/`; AI results never modify the
   original pixels.
3. Learning contract: the modules you write yourself.
4. A deny rule for `data/raw/**` in `.claude/settings.json` and a hook that runs the tests.
5. Turn on the learning output style for learning sessions.

**Done when:**

- [ ] `CLAUDE.md` is in the repo
- [ ] The deny rule and the test hook work
