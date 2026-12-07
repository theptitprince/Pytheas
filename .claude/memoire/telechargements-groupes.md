---
name: telechargements-groupes
description: "ETDEL approves downloads in one batch: list them all, then launch them all at once so he validates in one go (07/11/2026)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: a020b5a0-4259-43c5-b501-9a34db2c3466
  modified: 2026-11-07T22:26:14.561Z
---

07/11/2026, after a list of six sources (file, source, licence, size): « si tu as des téléchargements, tu les lances tous maintenant, tous en même temps, comme ça je valide ».

**Why:** each download asks for his approval; one batch costs him one decision instead of six interruptions.

**How to apply:** still list file, source, licence and size first (project rule), then start every approved download in a single parallel command, each into its own `Monde/sources/telechargements/<source>/` with its `source.toml`. Do not drip-feed downloads one by one. Related: [[questions-regroupees]].

**Manche program (20/11/2026):** « oui, télécharge tout ce dont tu as besoin ». This is a general accord for the world of the Manche: no list beforehand. Conditions still hold:
- no account and no login;
- each set goes in the registry with its licence checked;
- a set under a licence that is not open still goes to him first.
