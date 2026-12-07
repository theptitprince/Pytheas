<!-- ETDEL © 2026 — rapport de l'agent capteurs : tâche radar_fouillis (J20, fouillis de mer et de pluie) -->
# Rapport : fouillis de mer et de pluie (agent capteurs)

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar`, branche `chantier/radar`, rien de commité. Rien côté client.

## Fichiers
- Nouveau `pytheas/serveur/capteurs/radar/fouillis.py` : lois du fouillis (fonctions pures).
- `echos.py` : `snr_rayons(…, meteo, texture)` rend `(snr, fouillis)` ; fouillis de mer sur les cases d'eau vues de
  l'antenne (cachées derrière terre et coques par le même horizon que le reste), pluie sur tout le champ, étalement par
  l'impulsion, atténuation de tous les échos ; `video(snr, bruit, fouillis)` tire fouillis + bruit en Rayleigh
  (mer : × texture gamma, donc loi K). Sans météo : même code, mêmes opérations qu'avant.
- `processus.py` : l'instantané porte `(vent m/s, direction vraie d'où il vient, pluie 0–1)` en plus ; vent moyen
  au navire porteur, zones de l'instructeur comprises (`environnement_effectif` + `reglages_locaux` du fournisseur),
  relu toutes les 50 pas (1 s) ; texture de la mer tirée par tour entier (générateur `radar_mer_<tour>`) ;
  `calculer_lot(…, meteo=None)`.
- `__init__.py` : docstring.
- Images : `D:\CLAUDE_CODE\_SIMU\captures\radar\ppi_6nm_vent20.png`, `ppi_6nm_vent35.png`, `ppi_3nm_vent35.png`,
  `ppi_6nm_pluie_forte.png`, `ppi_12nm_vent20_pluie_forte.png` (calcul hors serveur, vent du 270),
  `ppi_6nm_vent20_pluie_forte_lancement.png` (vidéo reçue en UDP d'un vrai lancement `--radar`). Vidéo brute, 0 dB
  noir, 50 dB plein, trait de `zone.toml` en rouge.
- Outils hors dépôt : scratchpad `radar\` (`tour.py`, `ppi.py`, `controles_fouillis.py`, `etendue.py`,
  `essai_fouillis.toml`).

## Lois et sources
- **Mer, σ⁰** : modèle du NRL (Gregers-Hansen et Mital 2012), polarisation H, coefficients de `NRL_SigmaSea.m`
  (−73,0 ; 20,781 ; 7,351 ; 25,65 ; 0,0054), angle de rasance à 4/3 R (sin ψ = h/r + h²/2kRr − r/2kR), F = 1 (modèle
  empirique, propagation comprise). Aire : r·∫g²dφ·cτ/2, diagramme vertical de l'antenne.
- **Vent → état de mer** : relation du GIT V = 2,15·SS^1,04 (Horst, Dyer, Tuley 1978 ; `GTI_SigmaSea.m`), bornée à 6
  (domaine du NRL). 10 kn → 2,3 ; 15 → 3,4 ; 20 → 4,5 ; 25 → 5,6 ; ≥ 28 kn → 6. Vent nul : aucun fouillis.
- **Gisement / vent** : facteur du GIT exp[0,2·cos φ·(1 − 2,8ψ)·(λ+0,015)^−0,4] : +3 dB face au vent, −3 dB sous le
  vent, NRL au vent de travers ; « plus de 5 dB » entre face et sous le vent dans l'exemple bande X de Watts, Baker,
  Ward 1990 (Part 2).
- **Amplitude de la mer** : loi K ; ν = Ward, Baker, Watts 1990 (Part 1, éq. 13) : log ν = ⅔ log ψ° + ⅝ log l − 1,7
  (H, sans houle), l = r·θ_H ; ν ≈ 0,15 à 0,17 ici (mer très « pointue », normal en H). Texture gamma(ν/L) par case
  sommée sur L cases (cτ/2) = gamma(ν) corrélée sur l'impulsion.
- **Pluie** : atténuation UIT-R P.838-3 (éq. 1–3, tableaux 1 et 3, H) : k = 0,00930, α = 1,290 à 9 410 MHz ;
  réflectivité Z = 200·R^1,6 (Marshall-Palmer), η = π⁵|K|²Z/λ⁴, |K|² = 0,93 ; volume du faisceau entre la mer et le
  sommet de la pluie ; Rayleigh.

## Correspondances ESTIME
- `pluie` → mm/h : 0,3 → 4 (MSC.192(79) § 5.3.1.3.3 « light rain »), 0,6 → 8 (milieu géométrique), 1 → 16 (« heavy
  rain »), linéaire. Écart avec l'OMM (faible < 2,5 mm/h) assumé : on suit la norme radar.
- Sommet de la pluie 2 500 m (hauteur de pluie de l'UIT-R P.839-4, isotherme 0 °C pris à ~2,1 km, carte non relue).
- Relecture du vent et de la pluie toutes les secondes simulées (choix de conception).

## Contrôles
**Vent nul et pluie nulle** : 3, 6 et 12 NM, tour complet : **identique au bit près** à la vidéo d'avant la tâche.

**Mer, vent de travers, échelle 6 NM (0,7 µs), antenne 31,6 m** (σ⁰ tiré du fouillis moyen calculé / NRL publié
recalculé à part / mesuré sur la vidéo bruitée quand C/N > 0) :

| État | 1 NM (ψ 0,97°) | 2 NM (ψ 0,48°) | 4 NM (ψ 0,22°) |
|---|---|---|---|
| 2 | −49,0 / −49,5 (+0,45) ; sous le bruit | −52,0 / −52,2 (+0,24) | −56,2 / −56,3 (+0,14) |
| 4 | −38,8 / −39,2 (+0,43) ; vidéo −39,4 | −41,4 / −41,6 (+0,23) | −45,4 / −45,6 (+0,14) |
| 6 | −31,6 / −32,0 (+0,42) ; vidéo −32,3 | −34,0 / −34,3 (+0,23) ; vidéo −35,0 | −37,9 / −38,1 (+0,13) |

Tout à ±0,5 dB du NRL (tolérance ±2 dB) ; la moyenne de la vidéo (texture + chatoiement + bruit) retrouve le niveau
à 1 dB près.

**Portée du fouillis** (C/N moyen = 0 dB ; face / travers / sous le vent, NM) :
- 6 NM (0,7 µs) : état 2 : 1,2/1,0/0,8 ; état 4 : 2,2/1,8/1,5 ; état 6 : 3,2/2,8/2,4.
- 12 NM (1,2 µs) : état 2 : 1,3/1,1/1,0 ; état 4 : 2,4/2,1/1,8 ; état 6 : 3,6/3,1/2,7.
- Étendue visible (1 % des cases au-dessus du seuil de fausse alarme 10⁻⁴ du bruit seul, pointes de la loi K) :
  20 kn : 3,0 à 3,4 NM face au vent, 2,2 à 2,6 sous le vent ; 35 kn : 4,0 à 4,4 et 3,1 à 3,3 NM.
- Ordre de grandeur publié : aucune norme ne le chiffre ; repère trouvé (Ocean Navigator, article en ligne, vu
  seulement en résumé de recherche) : ≈ 2 NM pour une antenne à 30 pieds dans 5 pieds de creux, ≈ 6 NM pour un très
  grand navire. Nous : 2,4 à 3,4 NM pour une antenne à 104 pieds dans un état 4,5. Même ordre, plutôt court : le radar
  est calé au minimum OMI (affaiblissements 31,4 dB) ; un radar réel plus sensible voit le fouillis plus loin.

**Pluie, 10 NM aller-retour** : 4 mm/h : 2,06 dB (tableau 5 de la P.838-3 interpolé : 2,05 dB ; dans la chaîne, cible
à 10 NM : 2,06 dB) ; 16 mm/h : 12,30 dB (tableau : 12,25 ; chaîne : 12,30). Écho de pluie 16 mm/h au-dessus du bruit
jusqu'à 2,4 NM (3 NM, 0,3 µs), 4,8 NM (6 NM), 5,5 NM (12 NM) ; 4 mm/h : 1,1 / 3,0 / 3,7 NM.

**Déterminisme** : deux lancements réels (`essai_fouillis.toml` : vent 20 kn du 270, pluie 1, 30 s) : 24 086 rayons
communs, **24 004 identiques au bit près**, les 82 autres tous calculés sur un autre instantané (un instantané sauté,
comme avant la tâche) ; deux calculs hors serveur vent + pluie, 3 tours : identiques.

## Coût
- Tour complet (2 048 rayons, zone d'essai ; ce PC, autres processus en cours) : avant 0,30 / 0,33 / 0,27 s (3, 6,
  12 NM) ; après, calme 0,30 à 0,34 / 0,29 à 0,34 / 0,26 à 0,34 ; vent 20 kn 0,44 / 0,44 / 0,38 ; vent 35 kn 0,43 /
  0,49 / 0,42 ; pluie seule 0,33 / 0,34 / 0,31 ; vent + pluie 0,35 / 0,41 / 0,37 s (≈ 18 % d'un cœur à 24 tr/min).
  Surcoût du vent : la texture d'un tour (2 M tirages gamma, ≈ 40 ms) tirée d'un coup au premier lot du tour ; lot
  le plus long 105 à 120 ms en lancement réel (58 ms avant), au même lot que le bruit du tour.
- Thread physique (rappel, mesuré en boucle) : 1,6 à 1,7 µs par instantané avant et après (calme ou vent) ; la
  relecture du vent (1 fois par seconde) coûte 0,6 µs, 28 µs avec une zone de l'instructeur (4,5 µs amortis par
  instantané). Lancements réels : 6 à 10 µs par instantané, comme les 4 à 20 µs déjà relevés (bruit de la machine).

## Limites
- Texture indépendante d'un rayon à l'autre : traits radiaux de la longueur de l'impulsion (visible à 3 NM, 35 kn) ;
  la vraie texture est corrélée sur des dizaines de mètres dans les deux directions et sur quelques secondes.
- ν établi pour 4 m de résolution en distance, appliqué à cτ/2 (10 à 180 m) : fouillis probablement trop pointu aux
  impulsions longues.
- Ni houle (0.33.0), ni fetch ni durée (mer établie), ni plafond d'état de mer au-delà de 6 (35 kn = 6).
- Pluie : ni cellules ni zones, pas de masque de la terre, ni réflexion sur la mer ; sommet ESTIME.
- Fouillis de mer dans les bassins du port comme au large (la grille ne distingue pas l'eau abritée).

## Questions (avec leur défaut)
1. **Corrélation de la texture** d'un rayon à l'autre et d'un tour à l'autre (taches au lieu de traits radiaux) :
   défaut : indépendante, à reprendre au radar définitif si l'aspect gêne ETDEL.
2. **ν aux impulsions longues** : défaut : formule de Ward, Baker et Watts telle quelle à la case cτ/2.
3. **pluie → mm/h** : défaut 0,3 / 0,6 / 1 → 4 / 8 / 16 mm/h (MSC.192(79)) ; à confirmer par ETDEL.
4. **Sommet de la pluie** : défaut 2 500 m (ESTIME), jusqu'aux zones de pluie de l'environnement.
5. **Calage au minimum OMI** (déjà posée, question 3 du rapport précédent) : le fouillis s'arrête un peu court (≈ 3 NM
   à 20 kn) ; défaut : minimum OMI.
6. **Facteur de vent signé** (cos φ) plutôt que |cos φ| du code de référence : défaut signé (au vent plus fort).

## Références
### Documents utilisés
- Tâche `.claude/taches/radar_fouillis.md` ; rapport `.claude/taches/journal/radar_provisoire.md`.
- `docs/20_instruments.md` § 6.3 ; `docs/recherches/ressources_libres.md` § 9.2, 9.5 ; `docs/recherches/bridge_command.md` s.
- Gregers-Hansen V., Mital R. (2012), *An Improved Empirical Model for Radar Sea Clutter Reflectivity*, NRL/MR/5310--12-9346 ;
  code `NRL_SigmaSea.m` et `GTI_SigmaSea.m`, dépôt scivision/nrl-radar-sea-clutter (MIT), lu le 14/11/2026.
- Horst M. M., Dyer F. B., Tuley M. T. (1978), *Radar sea clutter model*, Int. IEEE AP/S URSI Symposium (GIT).
- Ward K. D., Baker C. J., Watts S. (1990), *Maritime surveillance radar. Part 1: Radar scattering from the ocean
  surface*, IEE Proc. F 137 (2) ; Watts S., Baker C. J., Ward K. D. (1990), *Part 2: Detection performance prediction
  in sea clutter*, IEE Proc. F 137 (2), 63-72.
- UIT-R P.838-3 (03/2005), *Specific attenuation model for rain for use in prediction methods*.
- Marshall J. S., Palmer W. McK. (1948), *The distribution of raindrops with size*, J. Meteor. 5.
- Battan L. J. (1973), *Radar Observation of the Atmosphere*.
- OMI MSC.192(79), § 5.3.1.3.3.
- Code : `pytheas/commun/types.py`, `aleas.py` ; `pytheas/serveur/monde.py`, `environnement/champs.py`.
### Documents utiles
- UIT-R P.839-4 (hauteur de pluie) ; Ward, Tough, Watts, *Sea Clutter: Scattering, the K Distribution and Radar
  Performance*, IET ; Nathanson F. E., *Radar Design Principles* ; MathWorks, documentation `seareflectivity`
  (conventions du GIT et du NRL) ; Bowditch, *American Practical Navigator*, chap. 23.
