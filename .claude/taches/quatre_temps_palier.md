<!-- ETDEL © 2026 — tâche : quatre-temps, premier palier de la prise de charge en mode combiné (27/11/2026) -->
# Quatre-temps : premier palier (questions 9 et 10 de `docs/10_physique.md`)

Copie : `chantiers\palier` (Pytheas, `chantier/palier`, depuis `main` 176a7cc). Interpréteur : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie, `pytheas.__file__` vérifié dans la copie. Accord de l'orchestrateur général (27/11/2026).

## Constat
Depuis le Stop en mode combiné, l'enveloppe de charge admise part 0,24–0,27 alors que la charge réelle est 0,06–0,085 (0,18 de trop). 50 % de puissance sont atteints en 33–36 s après l'ordre. Source relue (journal `mak_relecture.md`) : MaK *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 p. 10 : combinateur 1 → 2 en 50, 2 → 5 en 180 (unité non imprimée, secondes supposées) ; point 1 ≈ 60 % du régime, ≈ 5 % de puissance ; point 2 ≈ 95 %, 51–53 % (lus sur la figure, non cotés).

## (a) Agent `propulsion` : état initial de l'enveloppe
- Trouver pourquoi l'enveloppe part au-dessus de la charge réelle à l'ordre (`pytheas/serveur/physique/machine.py`, `charge_admise_0`, `programme_charge_*`) et la faire partir de la charge réelle. Correction d'un état initial faux, pas un réglage : aucun coefficient publié, fiches inchangées, pente MaK inchangée ; état dans `EtatNavire`, fonctions pures.
- Mode manœuvre et deux-temps inchangés.

## (b) Agent `validation` (indépendant de (a)) : critère E4-18
- `pytheas/banc_essais/quatre_temps.py` : mesure « ordre au Stop en combinateur → point 2 » = temps de l'ordre jusqu'à puissance ≥ palier du programme (0,50), bande 50 s ± 10 % ; source MaK VM 43 C 08.2012 § 2.4 p. 10 (combinateur 1 → 2) ; points 1 et 2 `# ESTIME` (lus sur la figure) ; libellé « bande à confirmer par ETDEL ».
- Tracés de la puissance et de `charge_admise_0` (sondes `arriere.SONDES_LIMITEUR`).

## (c) Vérifications
E4-10 et E4-18 des cinq quatre-temps (barfleur, cote_d_opale, eflexer, pride_of_kent, roulier_coraggio) ; `pytest -m "not lent"` ; rejeu au bit près d'une session d'avant (écart attendu pour les quatre-temps seulement) ; banc complet (orchestrateur prévenu avant) : 15 écarts gardés, aucun gagné.

Commits sur `chantier/palier`, identité theptitprince par variables d'environnement, message en français « Pytheas, travail en cours vers 0.29.0 — quatre-temps : … », sans mention d'outil, sans push, versions intactes.
Rapports : `journal\quatre_temps_palier_a.md`, `journal\quatre_temps_palier_b.md`.
