<!-- ETDEL © 2026 — rapport : creux 3D de la voie C derrière les faces de quai (agent monde_3d, mesure seule) -->
# Voie C : creux 3D derrière la face de quai, rapport
**Réponse.** Au niveau 15, le creux ne se voit pas : `terrain.glb` reste identique (0 nœud changé). Aucun remède n'est nécessaire au 15. Il faut une seule ligne au 13, à cause d'un effet de bord. Le 11 change, mais seulement dans l'anneau lointain.

**Ce qui a été mesuré.** La règle est simulée sur les maîtres de `fusion_seine` (scripts dans le scratchpad, `creux\`). Deux lectures de la règle ont été essayées : (a) la maille de 5 m de la grille ; (b) le carré entre quatre nœuds, avec ses quatre coins.
- **Nœuds abaissés, côté terre.** Le Havre : 640 en (a), 1 234 en (b). Port 2000 : 3 064 en (a), 6 045 en (b). Ils sont jusqu'à 3,5 m derrière la face en (a), 7 m en (b).
- **Profondeur sous le dessus du quai.** Médiane 11,2 m au Havre (p5 4,2) et 14,6 m à Port 2000 (p5 10,9). C'est plus que les 5 à 7 m attendus : le dessus est entre +4 et +5 m NM, le pied entre −7 et −10 m NM. Le chiffre de 5 à 7 m correspond au pied sous le NM au Havre (médiane −6,9 m NM). Prendre le pied en médiane des voisines au lieu du plus profond ne change rien.
- **Largeur derrière l'arête où la grille lit l'eau (< PM95), médianes avant → après :**
  - au 15 : de 2,3-2,5 m à 5,5 m en (a), 8,8 m en (b) ;
  - au 13 : de 6-6,5 m à 9,5-9,8 m en (a), 12,5-12,8 m en (b) ;
  - au 11 : de 24 m à 26-31 m en (a), 31-37 m en (b).
  
  Ces largeurs décrivent la grille que lit le moteur, pas le terrain affiché.

**Visible de la passerelle ?** Non.
- **Au 15.** Tous les nœuds abaissés sont sous une plate-forme cotée du maître. Le terrain 3D y prend `generer.sol` (la maille libre la plus proche, plafonnée sous la dalle) et ne lit jamais leur cote. Ce terrain passe donc déjà sous la dalle, à la cote du fond, 5 à 10 m derrière la face (vue `quai_c_creux_sous_dalle.png`). Il reste couvert par la dalle et le parement, qui descend jusqu'au terrain 3D, et non jusqu'au MNT.
- **Autres éléments.** Sol dessiné, bollards, défenses, remarquables et bâti se calent sur `sol_visible` (le dessus de la dalle) : ils sont inchangés.
- **Pas de vue « après ».** Elle serait identique octet pour octet à `quai_c_creux_avant.png` (Blender, tuiles livrées de `manche`, quai LHV-SLCONS-0020, 30 m de hauteur, eau à −3 m NM).
- **Au 13.** Entre 21 et 34 nœuds changent par maître ; ils **montent** (jusqu'à +19 m : −14,80 → +4,24). La cause est `monde.preparer`, `S["abaisse"] = sol5 != f5` : un nœud abaissé à la cote que `sol` lui donne déjà (405 sur 640 au Havre, 2 635 sur 3 064 à Port 2000) ne compte plus « sous dalle », et sa maille de 10 m retombe sur la moyenne. Avec un pied décalé de 1 cm, ces changements disparaissent : la cause est confirmée.
- **Au 11.** 101 nœuds changent au Havre, 552 à Port 2000. Entre 8 et 53 mailles de 50 m passent de terre à eau. Ce niveau n'est affiché qu'au-delà de 10 km.

**Remède proposé.** Dans `outils/monde_3d/monde.py` (`preparer`), définir `abaisse` par le masque des plates-formes (le contraire de `libre` dans `generer.sol`), et non par l'inégalité des cotes. Coût : 2 à 3 lignes ; les grilles et le niveau 15 ne changent pas.
- **Tuiles touchées :**
  - grilles `altitude.bin` des tuiles de 15 à quai : 7 au Havre, 26 à Port 2000, en partie communes ;
  - grilles des tuiles de 13 et de 11 qui les contiennent ;
  - `terrain.glb` des tuiles de 11 1024/699 et 1025/699 ;
  - sans le remède, aussi `terrain.glb` des tuiles de 13 4098/2796, 4099/2796 et 4100/2797.
- **Contrat du monde : inchangé.** Le moteur lit les grilles, abaissées au pied. Phileas affiche `terrain.glb`, la dalle et les parements, inchangés au 15.

**Non vérifié.**
- Aucune chaîne relancée : agrégation simplifiée, sans fonds dragués, contours ni rangs.
- Effet sur les dérivés et cellules S-57 (`derives.py` lit le MNT : périmètre de monde_s57).
- Si Phileas dessine le 13 sous le 15 près du navire.
- Aucun rendu Godot.
- La vue est tirée de tuiles livrées qui peuvent être plus anciennes que les maîtres de `fusion_seine`.

## Références
Utilisés : `.claude/taches/monde_quai_c_creux.md` ; `journal/quai_fond_face.md` ; `outils/monde_s57/fonds.py` ; `outils/monde_3d/generer.py`, `monde.py`, `grilles.py`, `decor.py` (`chantier/reservoirs`, 9896e34) ; `docs/30_monde.md` § 7.5. Utiles : `docs/10_physique.md` § 5.8 ; `docs/00_cadre.md` § 4.7.

## Suite : lecture étroite (c, nœuds devant la face) et lecture (b), côte à côte
| | (c) devant la face, lus à terre | (b) quatre coins côté terre |
|---|---|---|
| Nœuds changés (faces touchées) | le_havre 18 (10 faces), port_2000 31 (15), havre_bassins 77 (7), seine_estuaire 9 (4), antifer 0 | 1 257 (35), 6 024 (81), 11 010 (212), 174 (4), 2 (1) |
| Grilles 15 / 13 / 11 | 26 tuiles de 15 ; 13 : 4098-4102 / 2796-2798 (7 tuiles) ; 11 : 1024/699, 1025/699 | 79 tuiles de 15 ; 13 : 9 tuiles ; 11 : 1024/697, 1024/699, 1025/698, 1025/699 |
| terrain.glb | 15 : 83 nœuds dans 12 tuiles (nœuds hors dalle : la terre devant le parement s'abaisse, la dent disparaît ; non regardé) ; 13 : 34 nœuds, aucun ne monte ; 11 : 42 mailles | 15 : 0 ; 13 : 75 nœuds montent (jusqu'à +19 m) ; 11 : 1 156 mailles |
| S-57 (derives, comparé à `fusion_seine\build\derives`, témoin sans règle identique) | le_havre : 6 DEPARE et 6 DEPCNT redécoupés, DRVAL1 inchangé (écart 0), estran inchangé (< 1 m²), SOUNDG 0 ; port_2000 : rien | le_havre : **derives s'arrête** (« carte plus profonde que le MNT : DRVAL1 0.0 m, fond −7,06 m ») ; port_2000 : rien |
| Défaut du 13 (`abaisse = sol5 != f5`) | toujours dans le code, sans effet visible ici (nœuds égaux au terrain 3D : 92) | se déclenche (75 nœuds) |
| Coût | `fonds.py` (monde_s57) : environ 25 lignes (côté eau de chaque segment, carrés coupés, pied) ; 3 lignes dans `monde.py` conseillées ; 12 tiles 15 à reconstruire | `fonds.py` : environ 10 lignes ; 3 lignes dans `monde.py` obligatoires ; contrôle de `derives.py` à revoir au Havre ; 79 tuiles de 15 |
Côté eau de la face : côté où la terre ne revient pas à 20 m (`# ESTIME`). Pied : la plus profonde des mailles en eau voisines. Faces de `manche` : 11 trouvées (havre_bassins 7, seine_estuaire 4) contre 14 annoncées ; le comptage du général n'est pas connu.

## Suite 2 : `abaisse` par les plates-formes, vue de la dent (chantier/quai_c, 3e8c930)
- **Code** (`outils/monde_3d/monde.py`, `preparer`, +9/−4) : `S["abaisse"]` vient maintenant du masque des plates-formes (`generer.plateformes`, mailles de 5 m dont le centre est sous une dalle) et non plus de `sol5 != f5`.
- **Contrôle de non-régression** : grilles et nœuds du terrain de toute la zone `embouchure_seine` (420 tuiles, 381 grilles) refaits dans un dossier temporaire. Bases et dérivés copiés de `fusion_seine`, rien écrit dans `build\`. Les grilles de 9896e34 sont identiques à `fusion_seine\build`, octet pour octet. Résultat : ancien code contre nouveau code, **0 nœud changé à tous les niveaux**, sur les MNT de 9896e34 comme sur ceux de 4b3f06c. Les grilles `altitude.bin` ne dépendent pas de `monde.py`.
- **Nœuds du terrain.glb changés** (9896e34 → 4b3f06c avec le nouveau code), tous à moins de 2 pas + 10 m d'une face :
  - 15 : 92 nœuds dans 8 tuiles, aucun ne monte, écart max 2,65 m ;
  - 13 : 32 nœuds, **aucun ne monte** ;
  - 11 : 24 nœuds, dont 14 qui montent de 0,06 m au plus (agrégat) ;
  - 9 : 13 nœuds, 0,01 m au plus.
- **Dent visible au Havre**, une seule :
  - lieu : coin entre la cale LHV-SLCONS-0036 et le quai LHV-SLCONS-0007 (603 675, 471 702) ;
  - effet : 9 nœuds libres passent de 3,15 à environ 1,5 m NM ;
  - tuiles : seul `terrain.glb` de 15/16392/11185 change ; les 8 voisines et tous les `ouvrages.glb` sont identiques.
  - Vues Blender à 30 m, eau à +2 m NM : `captures\monde_tuiles\quai_c_dent_avant.png` (terrain égal à celui de `fusion_seine\build`) et `quai_c_dent_apres.png` (la bande de terre au pied du parement passe sous l'eau).
- **Non fait** : pas d'essai dans le dépôt (le contrôle est fait par scripts au scratchpad, `creux\qc\`) ; pas de rendu Godot ; mobilier et bâti absents des vues.
