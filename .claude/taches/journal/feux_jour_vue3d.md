<!-- ETDEL © 2026 — compte rendu : feux éteints le jour, vue 3D -->
# Feux éteints le jour, vue 3D (17/11/2026)

Copie `chantiers\feux_jour_phileas`, branche `chantier/feux_jour`, rien commité.

## Ce qui a changé
- `socle/feux.gd:35-37` constante `SOLEIL_ALLUMAGE` (−6°, décision ETDEL du 17/11/2026, même valeur que `feux_navire.HAUTEUR_COUCHER` du serveur, écart voulu à l'AISM) ; `:110-114` `balisage_allume(exhibition, hauteur)` : vrai sous le seuil, ou si `exhibition` vaut 1 ou 2.
- `poste/vue3d/decor_balisage.gd:167` : l'entrée du feu garde `exhibition`.
- `poste/passerelle_3d.gd:1367` : `allume = allume and Feux.balisage_allume(entree.get("exhibition"), _soleil_hauteur)`. Les feux du message `zone` (ancien découpage, sans `exhibition`) sont des feux de nuit. Seuil de perception (`Feux.seuil`) inchangé.

## Valeurs d'`exhibition` trouvées (`balisage.json`, 31 et 62 feux)
- `le_havre` : null 27, 4 (2), 2 (2) ; `port_2000` : null 49, 1 (10), 3 (1), 4 (1), 2 (1).
- EXCLIT S-57 : 1 feu sans changement de caractère, 2 feu de jour, 3 feu de brume, 4 feu de nuit (d'après l'étude). « Nuit seulement » : 4 et absent. Allumés jour et nuit : 1 et 2.

## Contrôle
`godot --headless --path . --script C:\Users\Etienne\AppData\Local\Temp\essai_feux.gd` (script hors dépôt). Soleil +10°, −3°, −7° ; exhibition null, 4, 3 : éteint, éteint, allumé ; exhibition 1, 2 : allumé aux trois. Résultat : OK. Contrôle d'analyse `--check-only` de `passerelle_3d.gd` et `decor_balisage.gd` : sans erreur. Pas de lancement de la vue complète.

## Défauts pris
- Exhibition 3 (feu de brume) traitée comme feu de nuit (pas de brume dans la décision).
- Exhibition 1 comptée comme allumée de jour (feu « permanent » du § demandé) : 10 feux de `port_2000` concernés, à confirmer par ETDEL.
- Comparaison stricte `< −6°` sur la hauteur publiée, bascule nette.

## À voir à l'écran par ETDEL
Balisage éteint à midi et à −3°, allumé à −7° ; un feu exhibition 2 (Le Havre) visible de jour ; bascule au changement d'heure par l'instructeur ; feux du trafic inchangés (serveur).

## Références
Documents utilisés : `.claude\taches\feux_jour_vue3d.md` ; `.claude\taches\journal\feux_jour_etude.md` ; `docs/50_postes.md` § 11.2 ; `Pytheas\monde\le_havre\balisage.json`, `port_2000\balisage.json`.
Documents utiles : OHI S-57 éd. 3.1, attribut EXCLIT.
