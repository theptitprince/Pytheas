# Monde manche, tuile par tuile (demande d'ETDEL du 20/11/2026)

ETDEL : « j'aimerais avoir Antifer, Le Havre, baie de Seine et Seine au détail qu'on s'est dit, et toute la Manche au niveau le moins détaillé comme on a défini. Tu fais tuile par tuile en partant du Havre, et tu avances de tuile en tuile. Tu mets des sous-agents pour chaque tuile, et Fable s'assurera de leur raccord entre elles et corrigera si nécessaire. »

Précision d'ETDEL (20/11/2026) : « Tu fais les niveaux grande échelle et sans détails. On fera les tuiles détaillées et les ports plus tard. » Maintenant : la base seule (niveaux 9 et 11), sur toute la Manche. Antifer, quais de Seine, Port-Jérôme, Honfleur et autres zones fines : plus tard. Le Havre et Port 2000 se terminent (corrections en cours, essai).
Étendue (ETDEL, 20/11/2026) : la base va au-delà de Dieppe jusqu'à Dunkerque, puis la côte anglaise et le large.
Puis (ETDEL, 20/11/2026) : « Antifer on peut la finir. Le Havre et toute la Seine qu'on a définie aussi. » Donc au détail : Le Havre, Port 2000, Antifer, l'estuaire avec Honfleur, la Seine aval jusqu'à Port-Jérôme (quais S02 à S15, sas de Tancarville, Radicatel). Ailleurs, la base seule ; les autres ports plus tard.
Gel 2 de l'estuaire validé par ETDEL le 20/11/2026 (repère `seine_estuaire-gel-2`, 5e6483b) ; « on garde le même principe pour les fonds sur toute la Seine » : sondes de la carte d'abord, cote draguée entre elles, chenal parcourable contrôlé par profil (§ 7.6.4).

## Règles
- Unité de travail : une tuile de niveau 9 (§ 7.5.2). Ordre : 9/256/174 (Le Havre, Antifer, Fécamp, Honfleur, Seine jusqu'à Port-Jérôme), puis ses voisines, de proche en proche (baie de Seine 9/256/175 et 9/255/175 d'abord).
- Détail : zones fines comme décidé (`docs/30_monde.md`, découpage de l'embouchure, quais de Seine, Antifer) ; ailleurs la base (niveau 11 le long des côtes, 9 au large, ni villages ni bâti générique, § 7.5.2).
- Une tuile = un sous-agent (Sonnet ou Opus selon la tâche), dans sa copie de travail. Après chaque tuile, un agent Fable contrôle le raccord avec les tuiles voisines déjà faites (fonds, côte, relief, cellules, balisage aux bords) et corrige s'il le faut (décision d'ETDEL du 20/11/2026, qui étend pour ce raccord le rôle de Fable).
- Téléchargements : ETDEL, 20/11/2026 : « télécharge tout ce dont tu as besoin ». Accord général pour ce programme, sans compte et sans connexion, chaque jeu au registre, licence vérifiée ; un jeu dont la licence n'est pas ouverte reste soumis à ETDEL.
- Questions : chacune avec son défaut dans les questions ouvertes de `docs/30_monde.md` ; on avance sur le défaut.
- Rien dans `main`, `Pytheas\monde\` ni le dossier d'essai sans sa validation.

## Suivi
| Tuile 9 | Contenu | État |
|---|---|---|
| 256/174 | Le Havre, Port 2000 (faits, 451014c, essai reporté), Antifer (gels 3 et 4 proposés), estuaire et Honfleur (gel 2 validé, gels 3 et 4 proposés, f10c570), Seine aval et Port-Jérôme (téléchargements faits, 5a430f2 ; maîtres à venir), base : `base` faite, `base_fecamp`, `base_dieppe` et `base_seine_aval` (T3) faites (d04fc8f ; Seine sèche en amont de 0,364° E, question 48), quatre bases lues par tuile (bf42c14, monde 6f6d008eed03, recette 38/38, preuve 27/27 ; reste : rang et `[mentions]` des fenêtres neuves, `bati.py` l. 364 à une base), raccord contrôlé par Fable (fente du terrain au 11 corrigée, monde 07edbc97f6c9, 38/38, 27/27 ; `monde --tuile` ne refait pas les voisines Sud, Ouest et Sud-Ouest : à corriger dans `monde.py` avant 9/256/175), Seine en eau avec sa marée (c09ee43 : PM95 du fleuve d'après Hub'Eau, ZH = cote marine, `base` au transformateur exact, XX3SEINE éd. 2, monde 6838d448b9aa, 38/38, 27/27 ; pas de cellule XX3SAVAL, l'exporteur s'arrête sur M_COVR ; `monde --controle` s'arrête sur 106 écarts à l'ancien découpage ; marée du moteur à plat dans le fleuve, chantier Pytheas à ouvrir) ; cellules des fenêtres de base (39cd44f : XX3SAVAL éd. 1, XX3FECAM, XX3DIEPP et XX3SAVAL dans l'ENC_ROOT, monde 36c2d18cc422, recette 80/80, preuve 27/27 ; `base_couture` plante sur une fenêtre sans sonde) ; outils de tuile (f5ce082, 78876e2 : `--tuile` refait les huit voisines, contrôle des bords de `terrain.glb`, `monde --controle` au bout, trois outils à plusieurs bases ; monde 36c2d18cc422 inchangé, 80/80, 27/27) | en cours |
| 256/175 | baie de Seine Est : Deauville, Trouville, Cabourg (base) : côte dans `base` ; terres dans `base_auge` et `base_risle` (rangs 8 et 9, sans cellule : fenêtres toutes à terre, comme les ENC réelles), RGE ALTI 25 m sans trou ni falaise, `base_couture` corrigé, `base_bessin` à la même empreinte (31cb3aa, monde a145e8d649aa, recette CONFORME, preuve 27/27) ; raccord Fable (d118d2b : aucun défaut ; Risle maritime, Touques et avant-port de Deauville en eau, XX3SEINE éd. 3, monde de75cf27e23c, 108/108, 27/27 ; fonds de la Touques et de la Risle à refaire, dans `monde_base_255_175`) | fait, fonds des rivières en cours |
| 255/175 | Ouistreham, canal de Caen (base) : `base_bessin` (rang 10) et `base_caen` (rang 11, XX3PCAEN éd. 1) au monde ; l'Orne, l'avant-port, la Dives en eau ; le canal en bief à 3,40 m IGN69 (20812af) ; fonds des rivières par la carte (15c7319, 441c31f, XX3SEINE éd. 7) ; raccord Fable (48a0b03 : aucun défaut aux bords ; marche de l'Orne maritime corrigée ; monde 5fd0733d1a04, 0/136, 27/27). Restes : classement des cours d'eau (proposé au journal du raccord), avant-port de Ouistreham en estran dans XX3SEINE (recul de `derives.py`), question 51 | fait, classement et avant-port de Ouistreham à reprendre |
| 255/174 | le large devant Le Havre et Antifer (voie sud, base) : `base_large_barfleur` au rang 12, transformateur exact (MNT 61ab1bfa), XX3LBARF éd. 1 (8fc7557) ; raccord Fable sans correction (couture XX3LBARF/XX3BESIN : isobathes de 50 m décalées de 14,7 m au plus, 220 m discordants à 1°11,7' O, dus au transformateur approché de `base_bessin` : à reprendre en tête de 254/175) ; fusionné dans `chantier/3D` (653b054, monde b130728eaee3, 0/150, 27/27) | fait |
| 256/173 | côte du pays de Caux, Fécamp à Saint-Valery-en-Caux (voie nord, base) : `base_large_caux` au rang 20, XX3LCAUX éd. 1, tuile de 11 1027/695 (40677a6, monde 92b05483b3ba, 0/150, 27/27) ; défaut de lecture de la recette au bord du monde relevé (fiche pilote `base_large_somme` écartée) ; raccord Fable sans défaut aux bords (monde de la voie non reproductible : palette du sol lointain mesurée sur l'emprise des tuiles, `monde.py` à corriger ; recette au bord du monde ; XX3LCAUX sans sonde, `derives.py`) ; fusionné dans `chantier/3D` (c061611, monde complet refait, fae84748b4c2, 0/164, 27/27) | fait |
| 254/175 | ouest du Bessin, baie des Veys, Cotentin Est jusqu'à Barfleur (voie sud) : `base_bessin` au transformateur exact (3a5bbf8, XX3BESIN éd. 2, couture avec XX3LBARF refermée), puis la tuile (daf5f2d : Vire et canal de Carentan en eau, XX3BESIN éd. 3, Litto3D des Veys ; `base_saint_lo` et `base_douve` à terre, rangs 13 et 14 ; tuiles de 11 1017 à 1019/700 ; monde c6f5fe6fb5e5, 0/178, 27/27) ; raccord Fable (62a17ce, 835bfce : aucun défaut aux bords ; la Vire et l'Aure passent en décor, barrière au Grouin : Pub 191 « small coasters » contre le site du port, plaisance et échouage seulement ; lit de la Vire mélange carte et Litto3D, sans objet en décor) ; fusionné dans `chantier/3D` (edb5bce, monde complet refait, 1c1ef0a3d43e, 0/220, 27/27) | fait |
| 257/173 | Saint-Valery-en-Caux, Dieppe, Le Tréport (voie nord, passée avant 257/174) : `base_dieppe` au monde (XX3DIEPP inchangée) ; fenêtres bornées `base_mers` (rang 21, XX3MERSB éd. 1) et `base_large_dieppe` (rang 22, XX3LDIEP éd. 1) ; six tuiles de 11 ; Dieppe (avant-port, arrière-port, bassins du Canada et de Paris) et Le Tréport (avant-port, port du Commerce) simulés, Saint-Valery-en-Caux en décor ; `[[plans_eau]]` à faire pour Canada-Paris et le port du Commerce (0c55717, 3f22fe9, monde ff7957411443, 0/192, 27/27) ; raccord Fable (da3dc38, 5deaa08 : aucun défaut aux bords ; bassin Duquesne et son sas en décor, précisé) ; fusionné dans `chantier/3D` (e08ff39, monde ff7957411443, 0/192, 27/27) | fait |
| 257/174 | Seine de 0,703° E vers Rouen (voie nord, après 257/173) : décor seulement, derrière une barrière invisible (ETDEL, 22/11/2026 : Seine simulée jusqu'au premier coude après Port-Jérôme ; marée du fleuve non prolongée, § 7.5.2). La fin du T3 (PK 323, vers Aizier, 0,61° E) est dans `base_seine_aval`, qui déclarait la Seine simulée jusqu'à 0,703° E : barrière à y poser, en classement seul. PM95 et ZH extrapolés sur la tuile (3,0 à 3,2 m NM, −4,99 m). Tâche `monde_base_257_174`, lancée le 22/11/2026 au soir. **Abandonnée** (ETDEL, 22/11/2026 : « aucune utilité… on ne peut pas y naviguer ») : seule la barrière du T3 est gardée | abandonnée |
| 258/173 | Somme : Ault, Cayeux, le Hourdel, baie de Somme, Saint-Valery-sur-Somme, Le Crotoy (voie nord, dernière tuile de la voie) : fenêtres bornées sur la tuile, `base_somme` recouvrant `base_mers`. Tâche `monde_base_258_173`, avec la barrière du T3 en tête. Commits :
- 4dfb655 : la barrière, PK ≈ 323,4, monde inchangé.
- 0336a0b : la tuile.
  - `base_baie_somme`, rang 23, XX3BSOMM éd. 1, sur toute la tuile.
  - Fonds de la baie à la tranche de la carte (`base_fonds.fonds_mer_carte`, actif par clé).
  - `grilles._bases` corrigé au bord des fenêtres.
  - Ports en décor.
  - Quatre tuiles de 11.
  - Monde eeb885e51fce, recette 0/234, preuve 27/27.

Raccord par Fable (0cad053) :
- aucun défaut aux bords ;
- carte non lue d'Ault à Cayeux (dalles du niveau 15 vides) : `niveau = 14` dans la fiche, 1 575 mailles changées, 93 ha d'estran de plus ;
- barrière du bassin de chasse écrite ;
- les deux outils communs laissent les autres fenêtres aux mêmes octets ;
- `carte_tranches` (alpha des dalles) à corriger à part ;
- hauteurs découvrantes non lues (question 61).

Monde 42bfc3dd6506, 0/234, 27/27 | prête à fusionner |
| 254/174 | Grandcamp, Utah, Saint-Vaast, Barfleur, côte Nord du Cotentin jusqu'à 1,40625° O, et le large (voie sud) : bande de 1,40625° à 1,3° O à couvrir par des fenêtres bornées (rangs 15 et 16 ; `base_cherbourg` recouvre `base_douve`). Barfleur classé ici ; Isigny attend ETDEL (question 56). Tuile commitée en b527656 (tâches `monde_base_254_174` et sa suite) :
- `base_val_de_saire`, rang 15, XX3VSAIR éd. 1 ; `base_large_cosqueville`, rang 16, XX3LCOSQ éd. 1 ;
- Grandcamp, Saint-Vaast, Barfleur, la Sinope et la Saire en décor ;
- sept tuiles de 11 ;
- monde 4025169802d7, recette 0 échec sur 248, preuve 27/27.

Raccord par Fable (c00c261) :
- aucun défaut aux bords ;
- barrières de la Sinope et de la Saire refaites de rive à rive (celle de la Saire au pont, `# ESTIME`) ;
- ruban de Lestre à Quinéville conforme à la carte ; étang de Gattemare à terre ;
- XX3VSAIR sans sonde (`derives.py`, à reprendre à part) ;
- joints du 11 au 9 à terre jusqu'à 4,5 m, à voir en 3D.

Monde 4025169802d7, 0/248, 27/27 | prête à fusionner |
