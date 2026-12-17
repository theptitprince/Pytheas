<!-- ETDEL © 2026 — journal : ECDIS, navire lissé entre deux positions et zoom continu à la molette (essai du 17/12/2026) -->
# ECDIS : navire lissé, zoom continu à la molette — journal

## État pour une reprise
- Chantier `ecdis_lisse`, branche `chantier/ecdis_lisse`, tâche `.claude/taches/essai_17_12_ecdis.md` : **fini**, tout est commité (17/12/2026, 20 h 30). Aucun push, aucune fusion.
- Commits : d4c11ae (journal ouvert) ; 081a879 (lissage, zoom à la molette, contrôle `verifier_lissage_ecdis.gd`) ; 0fa8d9e (consignes `docs/20_instruments.md`) ; 246666c (action `w` de molette dans le parcours souris des essais) ; 7eec240 (journal) ; 502823a (rédaction de la notice citée, question 69, journal).
- Reste à l'orchestrateur : relire, fusionner (fichiers touchés : `Phileas/poste/ecdis/{ecran,lignes,veille,souris_essai,lissage}_ecdis.gd`, `Phileas/outils/verifier_lissage_ecdis.gd`, `docs/20_instruments.md`), jouer la suite complète, ligne de `CHANGELOG.md` (non touché, pour éviter un conflit entre chantiers). Numéro de la question ouverte ajoutée : 69 (à renuméroter si un autre chantier a pris le 69).
- **Décision à confirmer par l'orchestrateur** (lecture du point 2 de la tâche) : vecteur, prédicteur, ERBL, Parallel Index et région de sécurité gardent leur forme calculée sur ce qui est reçu, mais **partent du navire dessiné (lissé)**, sinon ils sauteraient contre la coque une fois par seconde ; points de la trace, CPA/TCPA, alertes, curseur, MOB, TM et centrage restent sur la position reçue. Une ligne par lecteur à rendre si ce choix est refusé.
- **Relecture de l'orchestrateur (alertes du Parallel Index et de la région de sécurité), vérifiée dans le code, sans changement** :
  - `lignes_ecdis.gd` `alertes()` renvoie `{}`, déjà dans `main`. Les Parallel Index ne lèvent aucune alerte.
  - Les appelants de `geometrie_pi` (et de `_o()`, donc de la position lissée) sont le dessin, la prise à la souris (`_pi_sous`), la coupure au point (`_tronquer_au_point`) et la mesure d'essai (`_mesurer_pi`). Tous travaillent sur la ligne dessinée.
  - `veille_ecdis.gd` : la recherche Chart Dangers (`chercher`, l. 181) appelle `region_du_moment()` sans pose, donc sur `e._mesure`, la position reçue. Les Clearing Lines entrent dans cette recherche (`dangers(region)`). Crossing Safety Contour (`maj_etat`, l. 161) juge sur `e._mesure`. Seul le dessin de la région (l. 478) suit `e._pose_dessin`.
  - Aucun cas n'est ajouté à `verifier_lissage_ecdis.gd`, qui ne contrôle que le lissage pur et n'instancie pas l'ECDIS : il n'y a là rien à mesurer.
- Reste à ETDEL : juger à l'écran le lissage et le pas de la molette (question 69).

## Ce qui est fait
### 1. Navire propre lissé (`Phileas/poste/ecdis/lissage_ecdis.gd`)
Cause : la position vient du GGA, à 1 Hz (`Pytheas/pytheas/commun/nmea.py`, l. 88) ; les états arrivent à 10 Hz avec la même position pendant une seconde ; l'interpolateur la suivait fidèlement, d'où un saut par seconde. Le cap (HDT) et le ROT sont à 10 Hz : pas de saut.

Règle retenue, à chaque état reçu, sur ce que reçoit l'ECDIS seulement (position de la source choisie, u et v tirés de SOG et COG rapportés au cap, ROT ; jamais la vérité) :
- nouveau fix quand la position reçue change (ou premier état ; ou plus de 2 s sans changement ; ou u = v = 0 reçus alors que le fix avait une vitesse) ; on garde la position, l'heure t1, cap, u, v, r de cet état ;
- position dessinée = fix + déplacement donné par la formule du prédicteur (§ 6.4, `PredicteurEcdis.deplacement_navire` tourné du cap du fix) + écart × max(0, 1 − (t − t1)/D) ;
- au nouveau fix, écart = estimée de l'ancien fix à t1 − nouveau fix : le dessin reste continu et rejoint le fix linéairement en D = intervalle entre les deux fix (borné à 0,05–2 s) ; écart > 50 m (navire reposé) ou état sans avance d'heure (navire déplacé en pause) : pris tel quel ;
- navire stoppé : immobile, même en giration sur place ; cap non lissé (il suit le gyro à 10 Hz) ; heure qui recule : tout est oublié.

Source : décision d'ETDEL du 17/12/2026 (« lissé oui, comme sur un vrai ECDIS ») et formule du prédicteur du § 6.4. **La notice du VisionMaster FT est muette** sur un lissage, un filtre ou une estime entre deux fix (UG 3-16 : le navire avance à chaque mise à jour L/L ; l'estime d'UG 6-8 ne sert qu'à la perte de position) : lecture complète du PDF `docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf` par un sous-agent. Constantes ESTIME : question 69.

Dans `ecran_ecdis.gd` : second interpolateur nourri de la position lissée, `_pose_dessin` à côté de `_pose` (position reçue interpolée, inchangée). Interprétation de « le lissage ne touche que le dessin du navire » : passent sur la position lissée les seuls tracés accrochés au symbole, pour ne pas sauter contre la coque (coque, lignes de foi et de travers, origine du vecteur et des silhouettes et vecteur courbe du prédicteur, dont la forme reste calculée sur u, v, r reçus ; dernier segment de la trace ; ERBL ; Parallel Index ; région de sécurité dessinée sur le navire). Restent sur la position reçue : points enregistrés de la trace, cibles AIS et CPA/TCPA, alertes et recherche des dangers, curseur (relèvement, distance), MOB, Event Mark, Clearing Lines, départ SAR, TM, échelle auto, centrage. `_mesure` et `_propre` ne sont pas modifiés. Clé d'essai `--ecdis-essai poses` : pose dessinée et reçue à chaque image.

### 2. Zoom continu à la molette
Sur la carte : 2^(1/4) par cran (crans fractionnaires des pavés tactiles par `factor`), échelle passée en manuel, bornes 1:500 et 1:20 000 000. Molette sur l'échelle, sur + et − et clics des boutons : paliers inchangés (`_echelle_suivante`, qui ramène au palier voisin depuis toute valeur). L'échelle affichée (bouton 1:…, barre d'échelle, Overscale) est calculée sur le dénominateur réel ; le rendu S-57 n'a aucun cache indexé sur les paliers (Zoom Here donnait déjà des échelles quelconques).

### 3. Consignes
`docs/20_instruments.md` : § 6.7, puces « Navire propre lissé » et « Zoom à la molette » (écart voulu, ETDEL, 17/12/2026) ; question 69 (constantes) ; « position GPS à 1 Hz lissée » retirée de l'« À faire » 0.31.0. La tâche situait cette entrée dans `docs/50_postes.md` : elle était dans `docs/20_instruments.md` (l. 193) ; `docs/50_postes.md` n'en parlait pas et n'est pas touché.

## Ce qui est prouvé
- **Contrôle automatique** (chaîne réelle LissageEcdis → Interpolateur → 60 images/s, vérité synthétique, fix à 1 Hz, états à 10 Hz), `godot --headless --path Phileas --script res://outils/verifier_lissage_ecdis.gd`, rejoué par moi, code 0 :
  - route droite 15 nœuds : saut lissé 0,00003 m (brut 1,158 m) ; écart à la vérité 0,00003 m (brut 6,9 m) ;
  - giration 15 nœuds, 0,5 °/s : saut 0,0001 m ; écart 0,0001 m ;
  - vitesse +0,05 m/s² et ROT en rampe : saut 0,0004 m ; écart 0,025 m (a·t²/2 sur 1 s) ;
  - stoppé, giration sur place : déplacement dessiné nul ; navire déplacé en pause : pris tel quel ;
  - arrêt net : dépassement de 7,7 m (un fix à 15 nœuds), rejoint en 1 s ; GPS figé avec SOG tenue : 16,2 m d'avance au plus (borne 30,9 m) ;
  - seuils : saut 0,07 m (un demi-pixel à 1:500), écart 0,14 m (un pixel à 1:500).
- **Lancements réels** (serveur Pytheas du chantier, TCP 47440 / UDP 47441, fenêtre ECDIS hors écran, `--ecdis-essai poses`, Godot en ligne de commande ; aucune prise de l'écran, de la souris ni du clavier ; processus fermés à la fin, rc 0, aucune erreur dans les journaux) ; mesure image par image après 20 s, saut = écart du pas d'une image au pas attendu à la vitesse médiane des 30 images voisines :
  - `manche_ferry_215_maquette` modifié barre 15° (giration, ROT jusqu'à 19 °/min), 5 287 images : saut dessiné 0,005 m au plus ; position reçue : sauts de 4,06 m ;
  - `manche_ferry_215_maquette` (route droite, 8 nœuds), 5 583 images : saut dessiné 0,011 m au plus ; position reçue : 2,18 m.
- **Molette, événements injectés** (même lancement droit, `souris=…;w:800:450:n`) : 1:2 000 → 3 crans vers le haut → 1:1 189,2 ; 1 cran vers le bas → 1:1 414,2 ; 2 demi-crans (factor 0,5) → 1:1 189,2 ; échelle manuelle. Valeurs exactes (2 000 / 2^(3/4) = 1 189,2). L'échelle de départ 1:2 000 vient des réglages de l'utilisateur, lus sans être écrits (essais : aucune écriture).
- Captures (hors dépôt) : `D:\CLAUDE_CODE\_SIMU\captures\essai_17_12\ecdis_lisse_giration.png`, `ecdis_lisse_molette.png`, `ecdis_molette_avant.png`, `ecdis_molette_3_crans.png`.

- Contrôles existants : il n'existe pas de contrôle GDScript dédié à l'ECDIS (seulement `--ecdis-essai` en lancement réel) ; en tiennent lieu le contrôle ci-dessus, les deux lancements réels (rc 0, aucune SCRIPT ERROR) et `Pytheas/tests/noyau/test_depot.py` (sans réseau) : 11 passés.
- `docs/50_postes.md` relu (l. 772, « Reste de l'ECDIS », et tout le fichier) : aucune entrée du lissage.
- Capture `ecdis_molette_3_crans.png` : bouton 1:1,189, Overscale (x10.1), barre d'échelle allongée : l'échelle affichée est l'échelle réelle.

## Rapporté sans être rejoué
- Molette sur la zone de l'échelle, sur + et − : retour aux paliers (1:16 818 → 1:20 000) ; 60 crans arrêtés à 1:500 : sonde headless du sous-agent (événements injectés dans `_gui_input`), sonde effacée ensuite.
- Radar (hors périmètre, rien codé). Séance du 17/12 (`_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-17_185805_preparation`, lue seulement) : `anomalies.jsonl` vide ; bilan du radar : 10 787 instantanés déposés, 0 jeté, 29 sautés (0,27 %, aucun pendant les constructions de la fenêtre fine), calcul moyen 39,7 ms par lot (159,5 ms au plus), 0 erreur d'envoi ; échelles 6, 3 et 1,5 M. Code du client (`Phileas/poste/radar/`) : le navire propre y est tenu par l'estime de l'ARPA à chaque image (`arpa.gd`, `mettre_a_jour`), sans saut à 1 Hz ; la vidéo arrive par lots de 82 rayons toutes les 0,1 s (24 tr/min, `video_radar.gd`) et chaque écho n'est rafraîchi qu'au passage du faisceau, une fois par tour (2,5 s) : à petite échelle, l'écho de la terre avance par à-coups d'un tour à l'autre, comme sur un radar réel. Rien dans le journal ni dans le code n'indique d'autre saut.

## Non vérifié
- L'aspect à l'écran jugé par un navigant (ETDEL) ; le pas de la molette à l'usage.
- Bruit du GPS (capteurs parfaits aujourd'hui, jusqu'à J16) : avec un bruit, chaque fix déplacerait le dessin en douceur, ce qui n'est pas mesuré.
- Accéléré, pause, estime (DR), vérité du mode labo et tout-en-un : seulement dans le contrôle synthétique, pas en lancement réel.
- Recalage de l'heure du fix : la position du GGA est prise à l'heure de l'état qui la porte ; les lancements réels ne montrent aucun saut, l'alignement exact n'est pas mesuré.
- Clics sur les boutons d'échelle en lancement réel (bouton dessiné, introuvable par `b:` du parcours souris).

## Références
### Documents utilisés
- `.claude/taches/essai_17_12_ecdis.md` (tâche) ; `CLAUDE.md` ; `docs/00_cadre.md` § 2 (principes 2 et 4) ; `docs/20_instruments.md` § 6.4, § 6.6 (cadences), § 6.7, « À faire » 0.31.0, questions 62 et 69.
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`) : UG 1-2, 3-16, 3-20, 3-21, 3-42, 6-8 ; `docs/recherches/ecdis_visionmaster_ft.md`.
- `Pytheas/pytheas/commun/nmea.py` (cadences GGA, HDT, ROT) ; `Pytheas/pytheas/serveur/capteurs/mesures.py`.
- `Phileas/poste/ecdis/` (ecran, capteurs, lignes, veille, souris_essai), `Phileas/poste/interpolateur.gd`, `Phileas/socle/predicteur_ecdis.gd`, `Phileas/poste/radar/` (arpa, video_radar, ecran_radar).
- Séance `_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-17_185805_preparation` (serveur.log, anomalies.jsonl).
- `.claude/taches/journal/balisage_base_essai_reel.md` (méthode des lancements hors écran).
### Documents utiles
- `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`, section « En cours » ; `.claude/taches/journal/essai_exe_manche.md`.
