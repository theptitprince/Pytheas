---
name: essai-sur-son-ordre
description: "a real test (window on his screen) is announced first and launched only when ETDEL says; if work ends while he is away, wait"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2019d350-6900-4e98-bde0-12f06637eeaa
  modified: 2026-11-18T21:48:59.967Z
---

When a stage is ready for a real test (server + cabin window on his screen), tell ETDEL it is ready and wait: he says when to launch. If the work finishes while he is away, wait for him; do not open the window on your own.

**Why:** ETDEL, 18/11/2026: « tu me préviens avant l'essai. Je te dirai quand le lancer. Si tu as fini avant mon retour, tu m'attends. »

**How to apply:** finish production, recette, commit and Fable review, then report "prêt pour l'essai" and stop. Launch only on his go, and stop the processes you started (by PID, not every Godot or server on the machine) when he is done. Related: [[dire-clairement-quand-fini]].
