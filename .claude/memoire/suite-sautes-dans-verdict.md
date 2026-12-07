---
name: suite-sautes-dans-verdict
description: "a \"vert\" on a test suite must state tests skipped for missing files (copies lack monde/docs), else it is a false green"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 69f6e167-4ea8-4c8e-a90f-da233cf78496
  modified: 2026-12-01T08:57:07.065Z
---

A test suite run in a chantier copy skips tests whose data is absent (monde\manche, docs\, zones): "57 sautés" hid 3 real failures that main then showed (01/12/2026, orchestrateur général). Never call a suite "vert" from the pass count alone.

**Why:** chantier copies do not carry every file main has (monde, docs, zones le_havre/port_2000); skipped tests are not checks.

**How to apply:** in every suite verdict, give the skipped count and why; if tests touching the change are skipped (e.g. tests\navires against docs\40_navires.md, monde-based tests), copy the missing data into the copy or say "non vérifié" instead of "vert". Related: [[commit-quand-valide]].
