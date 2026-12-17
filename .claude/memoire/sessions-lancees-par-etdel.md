---
name: sessions-lancees-par-etdel
description: "Since 16/12/2026 the orchestrator launches and commands its own sub-sessions, Opus, medium to high effort (replaces \"ETDEL launches\")"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e2adf4c3-bf66-42c0-968d-b77a02106220
  modified: 2026-12-16T12:35:48.636Z
---

L'orchestrateur général lance lui-même autant de sous-sessions qu'il veut et les commande lui-même, en Opus, effort moyen à élevé selon le besoin.

**Why:** ETDEL, 16/12/2026 : « tu lances autant de sous session que tu veux, que tu commandes toi même, en opus moyen a élevé selon les besoin ». Cela remplace sa règle du 08/12/2026 (« tu me donnes les prompts et c'est moi qui lance »).

**How to apply:** `start_session` en `user_asked`, modèle Opus, effort `medium` ou `high`. Une session qui écrit du code a son chantier (jamais deux dans le même dossier). Je centralise les rapports, je reste seul à fusionner dans `main` et à reconstruire `_SIMU_ESSAI`, et je lui dis quand une session peut être fermée ([[sessions-a-fermer]]).
