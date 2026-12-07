<!-- ETDEL © 2026 — compte rendu : feux éteints le jour, côté serveur -->
# Feux du trafic : allumage soleil sous −6°

**Emplois du seuil** : un seul. `feux_navire.py:323` (définition) ; `scenario/exercice.py:170` (import) et `:506` (`NuitZone`, fixée au monde en `:478`) : commande le seul `nuit` de `feux_pnj` (`feux_navire.py:365`), donc les feux du trafic (navigation, mouillage, pêche, feux rouges des figés). Les marques de jour (`marques_pnj`) n'en dépendent pas. L'éclairage des ponts n'emploie pas ce seuil côté serveur (aucune autre occurrence). Aucun emploi à écarter.

**Changé** : `feux_navire.py:321-323` : `HAUTEUR_COUCHER = radians(−6)`, commentaire « décision ETDEL, 17/11/2026 », écart au RIPAM r. 20 b dit ; nom gardé. Bascule nette, visibilité < 2 milles inchangée.

**Marques de jour** : entre 0° et −6° le navire porte ses marques (indépendantes de la lumière, hissées jour et nuit) et aucun feu : conforme.

**Tests** (à recopier à la fusion) : `tests\scenarios\test_feux_trafic.py` (cas ajouté `test_9_3_feux_du_trafic_entre_0_et_moins_6_degres` : −3° éteints, −7,6° allumés, −3° visibilité 1 mille allumés ; docstring −6°). `tests\` recopié de `chantiers\instructeur`. `-m pytest tests\scenarios tests\serveur -m "not lent" -q` : 327 passés, 23 désélectionnés. `pytheas.__file__` dans la copie.

**Défauts pris** : heures d'essai du cas (20:35 et 21:10 UTC le 21/06/2026, zone d'essai) choisies par balayage de `position_soleil` à 46° N, 6° W.

## Références
`docs/50_postes.md` § 9.3 ; `.claude\taches\feux_jour_serveur.md` ; `.claude\taches\journal\feux_jour_etude.md`.
