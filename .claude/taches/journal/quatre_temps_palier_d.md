<!-- ETDEL © 2026 — compte rendu : quatre-temps, palier d'E4-10 et seuil du coup de fouet (partie d, agent validation) -->
# Palier d'E4-10 et seuil du coup de fouet (partie d)

Copie `chantiers\palier`, `chantier/palier`, tête 3b25004 ; `pytheas.__file__` vérifié dans la copie. Seul `pytheas/banc_essais/essais_j4.py` modifié (commit ci-dessous) ; `tests/propulsion/test_charge_mak.py` modifié sur place (non versionné).

## 1. E4-10, palier du combinateur
- `duree_palier_combinateur()` : somme de `programme_charge_durees_s` de la fiche (50 + 180 = 230 s, du point 1 à 1,0) plus une marge de 3 × `tau_charge_s` (3 × 10 = 30 s), soit **260 s** par palier (au lieu de 90 s). Marge `# ESTIME` : l'enveloppe rejoint la charge en exponentielle de constante tau_charge, 95 % de sa course 3 tau après la fin de la rampe. Valeurs lues dans la fiche. Source : Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 p. 10 (combinateur 1 → 2 en 50, 2 → 5 en 180).
- Le palier part du premier point du programme (0,10) : majorant, la charge au Stop (0,085) est dessous. Les huit paliers de l'essai (levier) ont la même durée, simulation 8 × 260 s.
- Borne ≥ 99 % inchangée. Essai mis en accord avec la loi sourcée : l'ancien palier de 90 s ne passait que parce que l'enveloppe partait 0,18 trop haut (0,265 au lieu de 0,085 au Stop).
- Banc : `--navire ferry_eflexer --essais modes lignes --rapport --tracer`, sortie `enregistrements\rapports\palier_d` : 3 essais, 33 critères, 22 conformes, 0 NON CONFORME, 0 écart consigné, 11 relevés.
- Critères d'E4-10 « modes » (tous conformes) : point fixe manœuvre 100,0 à 100,0 % ; pas 0,656 (< 0,995) ; point fixe combiné 100,0 à 100,0 % ; pas 0,656 ; combinateur fin de palier minimum 70,00 % (≥ 70 %) ; régime minimal transitoire 69,78 % (≥ 69 %) ; **combinateur, En avant toute : régime en fin de palier 100,00 % (≥ 99 %)** ; manœuvre pas 0 → 1 : écart 2,2 % (≤ 10 %), retour 1,8 s (5 s +10 %) ; décharge normale 30,4 s (≥ 30 s −10 %) ; giration 35° à 22,4 nœuds 99,6 % (≥ 98 %). E4-10 « avant ⇄ arrière » : tous conformes (vitesse du pas 0,0800 P/D/s, régimes 98,1–103,2 %, symétrie 14,3 / 14,1 s, pas extrême 0,986 / 1,000).

## 2. test_coup_de_fouet_sans_recul_du_pas
Le test : E-Flexer, combiné, point fixe (vitesse tenue), Stop établi, levier 0,942 ; juge 20 s : pas sans recul (≤ 0,005 de baisses), poussée ≥ celle de Demi, pas à 15 s.
- Attendu à 15 s : enveloppe de 0,0854 (charge réelle) à pente MaK 0,008/s (0,10 → 0,50 en 50 s) : 0,0854 + 15 × 0,008 = 0,2054, mesuré **0,2054** ; puissance admise 0,2054 de la puissance maximale (mesurée 0,1997) ; au régime de 15 s (69,8 %), le pas qui absorbe 0,2054 est **0,478** (évalué sur le modèle, pas balayé).
- Mesure sur 3b25004 : pas **0,4553**, soit 95 % de l'attendu (retard de la ligne et du servo).
- Mesure sur 176a7cc (worktree temporaire de la scratchpad, retiré) : enveloppe de départ 0,2654, à 15 s L = 0,3595, puissance 0,358, pas **0,6655**. Même mesure sur 3b25004 avec l'enveloppe de départ forcée à 0,2654 : résultats identiques à 4 décimales (0,3595 ; 0,358 ; 0,6655) : la part due au départ à 0,265 est donc la totalité de l'écart 0,6655 → 0,4553 (0,21).
- Le 0,6 jugeait l'ancienne enveloppe en avance : 0,6 = 90 % de 0,6655.
- Seuil : ancien (propulsion) > 0,4, **nouveau > 0,43** = 90 % de l'attendu 0,478, même proportion que l'ancien 0,6/0,6655 ; il laisse le retard mesuré de 5 % plus 5 % de marge, et un pas de 0,40 (propulsion) passerait désormais pour trop bas. Méthode en commentaire du test.
- `pytest -m "not lent" -q` : **2454 passed, 81 skipped, 179 deselected, 3 xfailed** en 228 s (sortie lue en entier).

## Références
Documents utilisés : `.claude\taches\quatre_temps_palier.md` ; journaux `quatre_temps_palier_a.md`, `_b.md`, `_c.md` ; `navires\ferry_eflexer\navire.toml` ([machine.dynamique]) ; `pytheas\serveur\physique\machine.py` (lecture seule) ; rapport `enregistrements\rapports\palier_d`. Documents utiles : `docs\10_physique.md` (§ 5.4, § 5.13) ; `docs\00_cadre.md` (§ 4.8) ; Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012.
