<!-- ETDEL © 2026 — compte rendu : comparaison du poste à la reprise d'écran ; fin « continuer » déplacée à 0 nœud -->
# Reprise d'écran (poste nettoyé) et fin « continuer » déplacée à 0 nd (27/11/2026)

Rien n'est commité. Copie `chantiers\defauts_instructeur` (`pytheas.__file__` vérifié dans la copie).

## 1. Comparaison du poste et de l'appareil (corrigé)
- `pytheas/serveur/reseau.py` :
  - l. 218 : import de `LONGUEUR_NOM_POSTE` et `_texte_sur` (depuis `cabines`) ;
  - l. 1555-1556 : `poste` et `appareil` de l'annonce passent par `_texte_sur`, mêmes fonction et bornes (40 et 64) que
    `Cabines.annoncer` ;
  - l. 1560-1561 : la reprise compare ces textes nettoyés. L'appareil avait le même défaut (corrigé).
- Test : `tests/serveur/test_reprise_ecran.py`, `test_reprise_poste_nettoye_ou_borne` (2 cas : poste à espace final,
  poste de 63 caractères). Sans la correction, les 2 cas échouent (vérifié en la retirant) ; avec, ils passent. Les 5
  tests existants, dont le garde-fou « /2 », sont inchangés et passent (7 passés).

## 2. Essai : fin « continuer » déplacée à 0 nd (sans correction)
Méthode : serveur réel sur le scénario d'essai (ports 47978/47979), client TCP Python (`pnj ajouter` ferry à 8 nd,
`route` de 2 points à 8 nd, fin « continuer »), attente de la phase `fin` (73 s), puis `deplacer` sur place à 0 nd ;
vitesse et phase relevées toutes les 10 s pendant 3 min. Script : scratchpad `reprise_poste\essai_fin.py`.

| t après déplacement | `main` (avant) | copie (après) |
|---|---|---|
| 0 s | fin, 0,00 nd | fin, 0,01 nd |
| 30 s | fin, 0,00 nd | fin, 2,43 nd |
| 60 s | fin, 0,00 nd | fin, 4,86 nd |
| 100 s | fin, 0,00 nd | fin, 8,00 nd |
| 181 s | fin, 0,00 nd | fin, 8,00 nd (cap tenu) |

- Avant : reste arrêté pendant 3 min. Après : réaccélère de 0,08 nd/s (même rampe que la décélération du navire) jusqu'à 8 nd
  en 100 s, puis continue indéfiniment. Confirmé : changement de comportement réel.
- Dernier point à 0 nd (copie) : décélération, arrêt au point en 109 s, phase `arret` ; déplacé à 0 nd, reste
  `arret`, 0,00 nd pendant 3 min.

## Contrôles
- `.venv\Scripts\python.exe -m pytest -m "not lent" -q` : 2488 passés, 69 sautés, 179 désélectionnés, 3 xfail (7 min 47 s).
- Processus lancés (tous arrêtés par PID) : serveurs 29472 (après), 4092 (`main`), 28488 (dernier point à 0 nd).

## Non vérifié
- Un navire à vitesse de fin nulle déplacé à vitesse non nulle, un navire à quai, une fin « continuer » avec vitesse au dernier
  point différente : non joués sur serveur réel (couverts par `tests/scenarios/test_route_arret.py`).
- Pas de Godot.

## Références
Documents utilisés : `CLAUDE.md` ; `docs\00_cadre.md` § 4.8 ; `journal\reprise_arret.md` ; `pytheas\serveur\reseau.py`,
`cabines.py`, `trafic\cinematique.py`, `salle.py` (`deplacer`) ; `tests\serveur\conftest.py`.
Documents utiles : `pytheas\commun\PROTOCOLE_RESEAU.md` (`deplacer`, `route`, `ecran`).
