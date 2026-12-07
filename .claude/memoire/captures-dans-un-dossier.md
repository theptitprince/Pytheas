---
name: captures-dans-un-dossier
description: "All captures of every project go in D:\CLAUDE_CODE\_SIMU\captures\<subject> (rule); bridge captures at maximum zoom-out (75 deg)"
metadata:
  type: feedback
---

Toutes les captures, de tous les projets, vont dans `D:\CLAUDE_CODE\_SIMU\captures\<sujet>\`, rangées par sujet, à jour, les périmées à la Corbeille. Aucun raccourci vers ce dossier (ni jonction dans Pytheas, ni lien dans les chantiers) : on écrit toujours le chemin complet. Vues de passerelle au dézoom maximum : `--champ 75` (`CHAMP_MAX`), le champ de départ d'une cabine.

**Why:** ETDEL, 07/11/2026 : « Tu me mettras toutes tes captures dans un dossier ? » et « Tu es bien dézoomé au maximum à chaque fois » ; 10/11/2026 : « toutes les captures à la racine de _simu dans un dossier capture (règle) ». Il juge sur ces images.

**How to apply:** toute tâche (claude -p ou agent) qui produit des captures les écrit là, avec le chemin complet dans la tâche ; à la fin, donner le chemin à ETDEL. Un zoom de diagnostic reste à part et se signale. Règle écrite aussi au § 14 de docs/90_organisation.md et dans CLAUDE.md.
