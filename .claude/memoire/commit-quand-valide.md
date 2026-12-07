---
name: commit-quand-valide
description: "ETDEL's rule of 15/11/2026 — a step he validates is committed at once, in every session; his validation is the commit order"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e2e7763c-28dd-4a3e-ab58-77b6f17ef060
  modified: 2026-11-15T18:17:09.645Z
---

« Règle : on commit quand on valide » (ETDEL, 15/11/2026). A step ETDEL has validated is committed immediately in its work copy; no separate commit order is needed, and validated work is never left uncommitted.

**Why:** sessions (notably the Monde ones) were waiting for an explicit commit order after his validation, which left validated work uncommitted and blocked integration into `_SIMU_ESSAI`.

**How to apply:** commit as soon as he says a step is validated; when orchestrating other sessions, relay the rule and expect a commit hash after each validation. Recorded in `docs/90_organisation.md` § 14.6. Commit conventions stay those of [[pytheas-commits-sans-outil]]; merges into `main` follow [[autonomie-gestion-agents]].
