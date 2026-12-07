---
name: copier-monde-conforme
description: "Before launching the next world chain in the same build, copy the conforming world out of build as a fallback"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 587598b7-da53-4337-8831-51227bc84e4a
  modified: 2026-11-29T15:35:20.659Z
---

Before launching a world chain that rewrites `build\` (fusion_seine or any integration copy), copy the last conforming world (`build\monde`, with its manifest) to a separate folder first.

**Why:** on 29/11/2026, chain D overwrote the conforming world of chain C. ETDEL's evening fallback (distribute C if D fails) and the recette's rehearsal on C were lost; no other intact copy of A or C existed.

**How to apply:** at the end of each conforming chain, copy `build\monde` to a dated folder next to the build, outside any tool's path. Say where it is in the report to the general orchestrator. Related: [[essai-sur-son-ordre]], [[dossier-essai-donnees-utilisateur]].
