---
name: dossier-essai-donnees-utilisateur
description: "The test folder is _SIMU_ESSAI (Pytheas, Phileas subfolders), rebuilt from Pytheas at each closed milestone; never mirror/delete over the user's own files in it (saved scenarios, sessions, config_locale.toml)"
metadata:
  type: feedback
---

Rule from ETDEL (11/11/2026): the compiled simulator he uses for trials and simulations lives in `_SIMU_ESSAI` with one subfolder per program (`Pytheas`, `Phileas`, others if needed). My interpretation of the location: `D:\CLAUDE_CODE\_SIMU_ESSAI`, next to `_SIMU` (he did not say beside or inside). It is rebuilt from Pytheas (`installation\construire.bat`) at each closed milestone, and he tests the simulator as designed, with no ad-hoc launcher.

**Why:** a `robocopy /MIR` once destroyed two scenarios he had saved from the instructor station, unrecoverable.

**How to apply:** when updating a test folder, list files present there but absent from the build first and keep them; never delete a file the build did not create (enregistrements, saved scenarios, config_locale.toml).
