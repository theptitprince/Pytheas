---
name: claude-p-dabord
description: "Work runs in Claude desktop, one step at a time validated by ETDEL: task file, his OK, domain subagent, report, his validation; no more claude -p (no API credit)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e2e7763c-28dd-4a3e-ab58-77b6f17ef060
  modified: 2026-11-17T23:39:55.110Z
---

ETDEL, 11/11/2026 : « Je n'ai plus de fond API, on repasse par claude desktop (règle). On garde le même procédé cependant, on avance par étapes, validées de ma part. » (Replaces the 10/11 rule where he launched `claude -p` himself on his API key.)

**Why:** no more API credit; he still wants to control each step.

**How to apply:** write each job as a self-contained task file `D:\CLAUDE_CODE\_SIMU\.claude\taches\<nom>.md` (report to `.claude/taches/journal/<nom>.md`), then detail it to him before any launch (ETDEL 11/11: « chaque tâche qui va être lancée sur mon ordre doit d'abord être détaillée, que je sache ce qui va être fait » — what will be done, files touched, checks, visible effects), and only on his order hand it to the domain subagent (Agent tool, project agents of `_SIMU\.claude\agents\`) from this session. Then read the report, verify, present the result; wait for his validation before the next step. Never give him `claude -p` commands any more. **Models (ETDEL, 18/11/2026, replaces Fable as orchestrator)**: Opus orchestrates and controls; Fable is advisor only (session advisor set to Fable via /advisor; bounded opinions, no production: physics choices before coding, protocol changes, review before merging into main, disputes with `validation`); work goes to subagents, Sonnet for bounded well-specified tasks, Opus for physics, protocol, cross-repo work, studies and the Monde generator; effort high at most for subagents; **the orchestrator session runs Opus at high effort** (ETDEL, 18/11/2026, general rule, replaces medium of 17/11; model Opus, 18/11/2026: « Opus en orchestrateur (de façon générale) avec Fable en advisor seulement »); small tasks; the orchestrator runs the long checks (test suite, bench, build, exe trials) itself in the background; long sessions are closed and replaced by fresh ones that restart from `CLAUDE.md` and the docs (`docs/90_organisation.md` § 14.6). Related: [[autonomie-gestion-agents]], [[dire-clairement-quand-fini]].
