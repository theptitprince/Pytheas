<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_maquette (agent monde_3d) -->
# Seine aval, étape 5 : maquette grise dans la pyramide (agent monde_3d, 27/11/2026)
Copie `chantiers\seine_aval` (34749b3) : aucun commit. Seuls changés : `[vues_3d]` de la fiche (+30 lignes, relue par tomllib) et `build/`. Maître et MNT maître aux mêmes octets avant et après. Journaux : `build/journaux/seine_aval/m1_grilles.log` à `m4_vues.log`. Scripts : scratchpad `seine_aval_maquette\`.
- **Fiche** : 10 vues, œil à 25 m, `# ESTIME` (cadrage), tirées du maître et de `[profils].chenal_axe`. Chaque œil est dans le contour, en eau (MNT −11,19) et dans un fond dragué (0001 à 0003). Les vues : `chenal_aval` (300 m sous le début de l'axe, vers l'amont) ; `s06`, `s07`, `s08`, `s10_s11`, `s12_s13`, `s14_s15` (de l'axe, reculé de 50 m, vers le milieu des ouvrages du groupe) ; `s09` (700 m en aval des deux cales) ; `evitage` ; `amont_vers_aval` (de DRGARE-0003 vers S12).
- **Arrêts d'outil et ce que j'ai décidé**
  - `monde.py` n'a pas d'option `--zone`. J'ai pris `--tuile` sur les tuiles que touche le contour. Changement le plus court (`monde.py` l. 1353) : `--zone <maître>` qui remplit `demandees` par `pyramide.tuiles_du_contour` du contour de la fiche, à chaque niveau.
  - Il fallait passer `grilles.py` avant, car ces tuiles n'avaient pas de grille. Je l'ai lancé sur les 28 tuiles touchées et leurs voisines de 15 et 13 (à cause de la toile).
  - La copie n'a pas tout ce que la chaîne lit : MNT de `base_large_hurd` et `base_hastings` (ignorés par git), dérivés de ces deux fenêtres et de `seine_estuaire`. Ils sont lus en place dans `chantiers\fusion_seine`, sans rien copier ni écrire, par l'enveloppe `lancer.py`. Les MNT sont aux empreintes de la fiche. Pour `seine_estuaire`, maître, MNT, fiche, `derives.py` et `gabarit.py` y sont aux mêmes octets.
- **Grilles** : 35 tuiles écrites, deux passes aux mêmes SHA-256.
  - **F5 = MNT maître au bit près** sur les 211 810 mailles de `seine_aval` (0 écart).
  - Toile : 5 135 nœuds de 15 et 1 299 de 13, tous en mer de la base.
  - Le contrôle s'arrête ensuite sur `9/256/171/fonds_25.json`, absent de la copie (une tuile de 9 jamais produite ici). C'est hors de la Seine aval, pas poursuivi.
- **Monde**
  - Les 29 tuiles demandées : 21 de 15 (16427 à 16434, 11184 à 11190), 5 de 13 (4106 à 4108/2796, 4108/2797, 4107/2795), 2 de 11 (1026 et 1027/699) et 9/256/174. Pourquoi : le contour du maître les touche, et leur grille a changé (13, 11 et 9 agrègent F5).
  - L'outil y ajoute 18 tuiles : les voisines de même niveau et les mères de 13.
  - Sur 47 tuiles, 45 ont un terrain ; 9/255/173 et 9/255/174 n'ont que leur grille.
  - Les 21 tuiles de 15 : 112 318 triangles de terrain et 4 970 d'ouvrages, 3,6 Mo. 68 `id_monde` construits (les 50 du maître et 18 terre-pleins), aucun flottant. Index : 351 tuiles.
  - **Deux passes : mêmes SHA-256 sur 254 fichiers.** `remarquables/` est refait en entier (106 fichiers ajoutés).
  - Le manifeste (`2f19920e740e`) n'est plus à jour : je n'ai lancé ni `donnees_moteur --monde` ni `paquet`.
- **Contrôles, sortie réelle**
  - `monde --controle` s'est arrêté sur `controler_terrain` (`monde.py` l. 821) à cause de 6 tuiles périmées de la copie, hors du lot (Honfleur : 15/16404 à 16406 et 16409/11193, 13/4101 et 4102/2798 ; glb du 25/11, écart jusqu'à 5,68 m).
  - Je l'ai rejoué tuile par tuile : 345 tuiles sur 351 sont justes. Sur le lot, sommets à la cote de la grille (0,007 mm) et 54 bords communs identiques.
  - Ouvrages du lot : chaque `id_monde` une fois, morceaux sommés égaux à la pièce (1,7e-8).
  - Mesuré par moi : dessus à la cote du maître (écart max 4e-7 m), têtes des cales 4,85 et 4,05 ; dessus des polygones dans le maître à 0,03 mm. Les passerelles sont des tabliers de 2 m sur l'axe du trait (1,00 m).
  - **Non rejoués** : contrôles des placements, de l'habillage et du sol, et le contrôle `jours` (`monde.py` n'en a pas). « Aucun jour » n'est vu qu'aux vues.
- **Non construit**
  - Étape 6 : balisage, les ducs-d'Albe (aucun MORFAC au maître), les pontons (dont celui du feu de S09).
  - Étape 7 : le bâti propre au maître.
- **Vues** : rendu à moi (`rendre.py`, `rendre_blender.py`), pas un outil du dépôt. 54 tuiles du monde. Les faces des tuiles grossières sous une tuile plus fine qui a un terrain sont ôtées (557 001), comme le masque de Phileas. Eau transparente au NM, sans placements. Toutes regardées :
  - Échelle juste : fleuve de 350 à 450 m, coteau boisé de la rive gauche (stries de 5 m) et Marais Vernier plat.
  - Quais, perrés et enrochements : un mur blanc vertical continu de 4 à 5 m au-dessus de l'eau à mi-marée. **Les perrés et enrochements sont d'aplomb, pas en pente.**
  - Appontements (S06, S11, S12, S14) : blocs pleins jusqu'au fond, longs murs blancs à dessus plat. Passerelles : tabliers minces, sans appui ; ceux de S07 s'arrêtent dans l'eau, faute des ducs-d'Albe.
  - Cales de S09 : pas reconnaissables à 700 m.
  - Estran gris-vert le long de la rive gauche ; fond plus clair sous le chenal.
  - Arrière-plans : terre-pleins industriels en aplats gris unis.
  - Au contour, côté eau à la coupe aval : bord du fond en dents de scie, au droit des tuiles de 15. À vérifier dans Phileas.
  - Pas de marche ni de face à l'envers vue ; aucun trou.
- **Non vérifié** : Phileas, OpenCPN, serveur (non lancés, comme demandé) ; raccord à la base vu d'en haut seulement ; ombres EEVEE tronquées (« shadow buffer full ») ; `chenal_aval` et `s06` mal cadrés (cible trop proche dans `s06`).
- **Vues** : `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\maquette\{dessus,chenal_aval,s06,s07,s08,s09,s10_s11,s12_s13,s14_s15,evitage,amont_vers_aval}.png`.

## Références
Documents utilisés : `.claude/taches/monde_seine_aval_maquette.md` ; `.claude/agents/monde_3d.md` ; `docs/30_monde.md` § 7.5, 7.8.1, 7.8.4, 7.12.1 ; `.claude/taches/monde_antifer_maquette.md` et son journal ; journaux `monde_seine_aval_squelette.md`, `monde_seine_aval_gel2.md` ; `config/zones/seine_aval.toml`, `antifer.toml`, `port_2000.toml`, `config/monde.toml` ; `outils/monde_3d/monde.py`, `grilles.py`, `generer.py`, `construire_blender.py`, `pyramide.py`.
Documents utiles : `docs/30_monde.md` § 7.5.3 (masque de Phileas) et § 7.10.1 ; `outils/monde_3d/donnees_moteur.py` (racine et manifeste) ; Khronos, glTF 2.0.
