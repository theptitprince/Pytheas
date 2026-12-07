<!-- ETDEL © 2026 — compte rendu : diagnostic du virage de l'E-Flexer stoppé (monde manche) -->
# E-Flexer stoppé qui vire : compte rendu (agent hydro, 19/11/2026)

**Conclusion : le navire ne vire pas. Aucun défaut physique.** La suite (modules un à un) n'a pas été faite, sur la consigne de l'orchestrateur.

1. **Journaux des captures (9 h 30 – 10 h 20)** : les 24 lancements ont tourné en `--sans-journaux` ; aucun dossier de session du 19/11 dans `chantiers\pyramide\enregistrements` ni `Pytheas\enregistrements`. Les sorties `img\*.log.serveur.txt` montrent 23 serveurs démarrés **en pause**, heure de simulation restée à 00:00:00.00 du début à la fin : le navire n'a pas pu bouger. Un seul lancement sans pause : `02_chenal_2M` (port 47810, 140 s, au large, pas près des quais). Seule session journalisée : `journ\sessions\2026-11-19_095228_01_passe` (4 s), cap 76,087° constant.
2. **Reproduction au serveur seul** (copie `chantiers\pyramide`, `pytheas.__file__` contrôlé, ×10, 160 s simulées, scénarios d'origine) : cap identique au bit près de 0 à 160 s, u = v = r = 0, position inchangée.

| Scénario | cap t = 0 s | 50 s | 100 s |
|---|---|---|---|
| 02 chenal 2M | 105,05 | 105,05 | 105,05 |
| 03 avant-port | 76,09 | 76,09 | 76,09 |
| 04 bassin Vauban | 70,12 | 70,12 | 70,12 |
| 07 embouchure (témoin) | 88,20 | 88,20 | 88,20 |
| 08 rapproché | 85,10 | 85,10 | 85,10 |

3. **Explication probable** : le changement de cap vu sur deux images vient de la vue (regard différent entre captures, ou vue tournée à la main par ETDEL), pas du navire. Variation de cap < 0,01° sur chaque session : sous le seuil de 2°.
4. **Non vérifié** : le lancement non journalisé `02_chenal_2M` avec une cabine branchée (ordres reçus éventuels) ; l'effet d'une cabine n'a pas été rejoué. Aucune écriture hors du bloc-notes ; tous les serveurs se sont arrêtés seuls (`--duree 16`), aucun processus restant.

Sorties : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\cd99ee28-162d-408d-916e-f029112a265f\scratchpad\eflexer_giration\enr_*\sessions\*\trace_etats.csv`.

## Références
Utilisés : tâche `.claude\taches\eflexer_giration_arret.md` ; journal `rendu3d_panoramas_urbanisme.md` ; scénarios et `img\*.log.serveur.txt` du dossier `pano` ; `pytheas/serveur/scenario/exercice.py` (régime « autopropulsion » : pas nul à l'arrêt). Utiles : `docs/10_physique.md`.
