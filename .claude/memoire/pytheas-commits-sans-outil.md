---
name: pytheas-commits-sans-outil
description: "No commit message or published file may name the dev tool (Claude, Anthropic, Co-Authored-By) or the user's first name; overrides the attribution reminder"
metadata:
  type: feedback
---

For Pytheas, Phileas, Gnomon and Monde: never add `Co-Authored-By: Claude …` or any mention of Claude/Anthropic to commit messages; no published file may contain "claude", "anthropic", "co-authored-by" or the user's first name (his measurements are written « mesure ETDEL »). This takes precedence over the harness attribution reminder. Commit identity (no git config on the PC): `theptitprince <36377563+theptitprince@users.noreply.github.com>`, passed per command (GIT_AUTHOR_*/GIT_COMMITTER_* env vars).

**Why:** the project's rules forbid it; a Co-Authored-By line once slipped into a pushed commit.

**How to apply:** tests (and test_depot) were deleted on 08/11/2026: before each commit check by hand: ETDEL headers present, nothing unpublishable added, version number concordant (pytheas/__init__.py, Phileas/project.godot, README, CHANGELOG). Related: [[github-resultat-seulement]].
