<!-- ETDEL © 2026 — compte rendu : quatre-temps, premier palier jugé en E4-18 (partie b, banc) -->
# Quatre-temps, premier palier jugé en E4-18 (banc)

## Ajouté (copie `chantiers\palier`, branche `chantier/palier`)
- `pytheas/banc_essais/quatre_temps.py` : mesure « ordre au Stop → puissance ≥ 50 % (point 2, 50 s ; bande à confirmer par ETDEL) » = temps de l'ordre jusqu'à la puissance réelle de l'hélice 0 ≥ palier, navire libre ; bande 50 s ± 10 %.
- `pytheas/banc_essais/references.py` : `E4_18_PALIER = 0.50`, `E4_18_PALIER_S = 50.0`, source MaK VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 p. 10 (combinateur 1 → 2 en 50, unité non imprimée, secondes supposées) ; points 1 et 2 `# ESTIME` (lus sur la figure, non cotés).
- `pytheas/banc_essais/rapport_complet.py` : le tracé « machine » ajoute un panneau puissance réelle et `charge_admise_0` (sondes `SONDES_LIMITEUR`) quand la série porte l'enveloppe (touche aussi les traces d'E4-17 si elles la portent). Fichier hors `quatre_temps.py`, dans le périmètre du banc.

## Chiffres (E4-18, `--essais machine`, 5 quatre-temps) : tous NON CONFORMES, attendu
| Navire | Ordre → puissance ≥ 50 % | Référence |
|---|---|---|
| ferry_barfleur | 35,1 s | 50 s ± 10 % |
| ferry_cote_d_opale | 33,1 s | idem |
| ferry_eflexer | 33,1 s | idem |
| ferry_pride_of_kent | 35,6 s | idem |
| roulier_coraggio | 33,6 s | idem |

Le tracé de l'E-Flexer montre l'enveloppe partant à 0,27 pour une puissance réelle de 0,08 (état initial, partie a), les deux courbes se rejoignant vers 15 s. Rien n'a été réglé pour faire passer le critère.

## Vérifications
- `pytest -m "not lent"` : 2452 passed, 81 skipped, 179 deselected, 3 xfailed (4 min 30 s).
- Rapport et PNG : `enregistrements\rapports\palier_b\` (copie `palier`) ; `<navire>_charge_{libre,tenu,urgence}.png`.

Références — utilisés : `.claude\taches\quatre_temps_palier.md` ; `.claude\taches\journal\mak_relecture.md` ; MaK VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 p. 10 ; `docs\10_physique.md` (E4-18). Utiles : `docs\00_cadre.md` ; `docs\90_organisation.md`.
