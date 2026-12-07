---
name: handoff
description: Use at the end of a work session, before switching to another model (Gemini/Antigravity, Codex), or when Cassius types /handoff. Updates HANDOFF.md and docs/LOG.md, saves versioned files, and commits (and pushes if the repo has a remote), so the next agent can pick up cleanly.
---

# Handoff

1. **State check.** Run `git status`. If a Rhino doc is open for this project, save it as the current version (`rhino/<name>_vNN.3dm`) without overwriting an existing file. If vNN exists and the geometry changed, bump NN. Check the project's AGENTS.md on whether .3dm files are committed or kept local.
2. **HANDOFF.md** (rewrite, keep it short):
   - Baton: who has it next (ask if not obvious; default is the other model).
   - Updated (today's date), current version, Rhino file, phase.
   - Last thing done (1–3 bullets, with file paths).
   - Next step (one concrete action the next agent can start on without asking).
   - Open questions for Cassius.
   - Do not touch.
3. **docs/LOG.md**: append the entry (date, agent, what changed, files, next).
4. **docs/MISTAKES.md**: make sure any mistake from this session is logged.
5. **Verify:** no claim in HANDOFF.md lacks evidence (label anything unverified as `assumed`).
6. **Commit:** `git add -A && git commit -m "handoff: <one line>"`, then `git push` if a remote exists. Large binaries (renders, .3dm): one commit each if they are big.
7. Tell Cassius in two lines: what was handed off and the next step.

Gemini follows the same steps from `agents/handoff.md` in the repo.
