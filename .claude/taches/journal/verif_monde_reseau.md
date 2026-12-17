# Vérificateur `verifier_monde_reseau.gd` sur le monde `manche` (17/12/2026)

Chantier `verif_monde_reseau`, branche `chantier/verif_monde_reseau`. Monde livré 618882b42f09, non touché.

## Verdict

- Avant : ECHEC, code 1, 2525 lignes, 692 lignes « ECHEC ».
- Après : ECHEC, code 1, 4 lignes « ECHEC » : les trois objets du monde que la vue ne sait pas poser, et le verdict.
  Mesure faite sur un serveur neuf, avec le code commité : 40 s au lieu de 98 s, sans dépasser le délai.
  Aucun feu en échec : 92 feux vus, les 599 autres jamais vus et restés éteints. Sur d'autres positions du navire, 88 à 94 feux vus.
- L'échec qui reste vient du monde livré, pas de Phileas. Il disparaîtra à la prochaine livraison si le monde est corrigé.

## Lancement

Le lancement suit l'en-tête du vérificateur. Le serveur du chantier tourne la nuit, hors des ports 47300 à 47399 :

```
python -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_ferry_215_maquette.toml --port-tcp 47600
    --port-udp 47601 --debut 2026-12-17T23:00Z --duree 900 --sans-journaux --sans-nmea
godot --headless --path Phileas --script res://outils/verifier_monde_reseau.gd -- --serveur 127.0.0.1 --port-tcp 47600
    --port-udp 47601 --role tout_en_un --navire propre --passerelle --sans-reglages
```

Les sorties complètes sont hors dépôt, dans le sous-dossier `verif_monde_reseau` du dossier de notes de la session orchestratrice, avec les sorties des voisins (`voisin_*.log`) :
- `verif_avant.log` : avant ;
- `verif_apres_frais.log` : après, sur serveur neuf ;
- `verif_apres.log`, `verif_apres2.log`, `verif_apres_final.log` : relances intermédiaires, sur un serveur déjà en route (cause 5 : les deux premiers) ;
- `verif_mutation.log` : contre-épreuve.

## Causes, et qui a tort

| # | Lignes avant | Cause | Qui a tort |
|---|---|---|---|
| 1 | 691 feux « 0 échantillons allumés et 0 éteints… ; ECHEC » | `_ecouter` attendait que **tous** les objets du balisage soient posés avant de prendre un échantillon. Trois ne le sont jamais (cause 3). Aucun feu n'est donc écouté. Au bout de `DELAI` (90 s), le contrôle passe sans le dire. La preuve : la durée du lancement (1 min 38 s) égale le délai, et les 691 feux ont 0 échantillon, sans exception. | Vérificateur |
| 2 | Latente, masquée par la cause 1 | Un feu était attendu allumé dès que sa séquence le disait, même avec l'œil hors du secteur ou au-delà de la portée. Au Havre, la plupart des 691 feux sont hors de portée (jusqu'au Solent), et 65 ont un secteur. La consigne l'écarte : `docs/30_monde.md` § 7.13.2, « À faire », et `docs/50_postes.md` § 11.2, « vu dans sa portée lumineuse… ». | Vérificateur |
| 3 | 3 « non posé », sans marque ECHEC | Voir ci-dessous. | Monde livré |
| 4 | Silencieuse : aucune ligne ECHEC, mais `_verifier` rendait faux | Le contrôle lisait « fond de la grille 4,7 m » contre `FOND_MIN` = 9 m. Ce n'est pas le bon fond. La grille lue est celle du message « zone », faite pour l'affichage : au pas de 5 120 m sur `manche` (`zone.py`, `_pas_message`, `COTES_MESSAGE_MAX` = 4000). Sur les fonds fins du serveur (`BathymetrieNiveaux.cote`, pas de 5 m), on lit 15,10 m au même point (n 471 729,28, e 602 544,84). `FOND_MIN` venait du bassin de la zone d'essai. | Vérificateur |
| 5 | Apparue après la correction 1 : ANT-LIGHTS-0031, 0 allumé, 430 éteints | Feu Fl 20 s dont l'éclat dure 0,5 s, sur le phare d'Antifer, `ANT-LNDMRK-0001`. Écouté un seul cycle de 21 s, l'éclat est tombé entre deux images. Au lancement suivant : 20 échantillons allumés, 800 éteints, 0 contraire. | Vérificateur (échantillonnage) |

Ni le serveur ni la vue 3D n'ont tort.
- Feux : `passerelle_3d.gd`, `_animer_feux`, montre chaque feu selon sa séquence, son secteur et sa portée lumineuse. Après correction, 0 échantillon contraire sur 691 feux.
- Objets : `decor_balisage.gd` refuse à bon droit de poser un objet sans cote, ou un voyant sans nœud où se poser.

## Les trois objets non posés

Aucun n'est voulu. D'après les journaux (`retrait_decoupage.md` : recette conforme, contrôle de `donnees_moteur --monde` passé), aucun contrôle du monde ne les a relevés. Ce n'est pas rejoué ici.

1. **ANT-BCNSPP-0006**, feu d'alignement arrière d'Antifer : 49,636186° N, 0,156687° E (x 607 611,50, y 488 410,95).
   **ANT-BCNSPP-0008**, feu d'alignement avant : 49,638557° N, 0,151932° E (x 607 262,98, y 488 667,66).
   - Dans `balisage.json` : `modele` nul (remarquables `feu_alignement_antifer_arriere` et `_avant`), `support` nul et **`cote` nulle**.
   - Leurs placements de `tuiles/index.json` sont cotés : sol à 114,11 m et 101,82 m.
   - Leur voisin ANT-BCNSPP-0005 est construit de la même façon (remarquable `feu_approche_antifer`, sans support) et porte bien `cote` = 7,43.
   - La consigne attend une cote. § 7.8.4, remarquables : « Une marque qui nomme un remarquable […] est posée comme lui : `modele` nul dans `balisage.json`, sa `cote` étant le dessus de son support ».
   - Cause probable, lue dans le code et pas rejouée : `outils/monde_3d/donnees_moteur.py`, branche `BCN` (vers la ligne 246).
     - On y fait `dessus = ducs.get(support, objets.get(support, {}).get("x3d_hauteur", fond))` ; sans support, `fond` est le MNT du maître, `None` hors de sa grille.
     - L'arrêt « hors de la grille du MNT, sans support ni feu cotés » ne joue pas, car la balise porte un feu coté (`foyers`).
     - La cote reste donc `None`. Les deux points, à terre à plus de 100 m d'altitude, seraient hors de la grille du MNT d'Antifer. À confirmer par la liste `hors_terrain` du rapport de `donnees_moteur`.
   - À changer, par l'agent `monde_3d` : donner à une balise remarquable hors de la grille la cote du pied de son placement (114,11 et 101,82), comme à ANT-BCNSPP-0005. Sinon, arrêter l'outil comme pour une balise sans feu coté. Puis relivrer le monde.
   - Effet en cabine aujourd'hui : aucun. Les tours sont des placements, conformes, et leurs feux ANT-LIGHTS-0029 et 0030 sont posés à leur foyer. Seule l'entrée du balisage reste sans place.
2. **BSOL-TOPMAR-0088**, voyant cylindrique rouge (TOPSHP 5, COLOUR 3, OSM node/672436720) du bateau-feu de Calshot Spit, `BSOL-LITFLT-0001` : 50,805834° N, 1,293943° W (x 502 776,74, y 617 437,38).
   - Le voyant demande le nœud « voyant » du modèle de son support, `flottant_feu`.
   - Le catalogue livré ne donne à `flottant_feu` que `"noeuds": {"feu": 7.0}`.
   - Effet en cabine : le voyant n'est pas montré.
   - À trancher par l'agent `monde_3d`, puis par ETDEL :
     - soit donner un nœud « voyant » à `flottant_feu` (`banque_balisage.py`) ;
     - soit ne pas exporter un voyant sur un support qui n'en porte pas, si le bateau-feu réel n'en a pas.

## Corrections, Phileas `outils/verifier_monde_reseau.gd` seul

- **Attente.** Le vérificateur attend que tous les modèles de la banque soient reçus, et non plus que tous les objets soient posés. Un objet non posé reste en échec, et porte désormais la marque « ; ECHEC ». Une écoute inachevée au délai est dite (« écoute des feux inachevée… ; ECHEC ») et fait échouer.
- **Attendu allumé.**
  - Un feu est attendu allumé quand trois conditions sont réunies :
    - sa séquence le dit (et il fait nuit, ou c'est un feu de jour : `Feux.balisage_allume`) ;
    - l'œil est dans son secteur (`Feux.couleur_vue`, relèvement grille depuis l'œil) ;
    - la distance de l'œil à son nœud est inférieure à sa portée lumineuse, à la visibilité et au seuil de l'image (`Feux.portee_lumineuse`).
  - L'œil, la visibilité et la hauteur du soleil sont ceux de la passerelle.
  - Aucune tolérance n'est ajoutée. Les références sont celles citées en cause 2.
- **Feu jamais vu.** Il passe s'il a été échantillonné et est resté éteint tout du long : c'est un contrôle de plus, non un relâchement.
- **Feu vu.** Il doit comme avant avoir été vu allumé, et éteint si sa séquence a des 0. L'écoute dure au-delà d'un cycle jusqu'à ce que ce soit le cas, dans la limite du délai.
- **Sortie par feu.** Chaque feu donne ses échantillons : allumés, éteints par la séquence, éteints hors de vue (dont hors du secteur et hors de portée), contraires. Le bilan donne les feux vus et les feux jamais vus restés éteints.
- **Fond.** Le navire doit être à flot au sondeur : sondes publiées non vides, et la plus courte ≥ `SOUS_QUILLE_MIN` (0 m). Les sondes sont calculées par le serveur sur ses fonds fins (`publication.py`, champ « sondes »). Le contrôle exige toujours une bathymétrie dans le message. Un échec est maintenant écrit « ; ECHEC ». Lu après : 16,13 à 16,63 m sous la quille.

## Preuves

- **Avant**, `verif_avant.log`, code 1 :
  - 691 feux à 0 échantillon ;
  - 3 « non posé » ;
  - « fond de la grille 4.7 m » ;
  - le reste conforme : position (écart 0,0000 m), convergence, 62 tuiles, 2461 objets posés sur 2464 avec un écart maximal de 0,000 m, remarquables, retrait des tuiles.
- **Après**, `verif_apres_frais.log`, serveur neuf, code 1, 40 s :
  - 3 « non posé ; ECHEC » ;
  - « feux : 92 vus, 599 jamais vus et restés éteints, sur 691 », 0 contraire ;
  - « sous la quille au sondeur 16.63 m » ;
  - le reste conforme comme avant : 56 tuiles, 2461 objets posés sur 2464, remarquables 189 sur 189.
- **Contre-épreuve**, `verif_mutation.log`, mutation retirée aussitôt (`git checkout`) : la passerelle, modifiée pour ignorer les secteurs des feux du monde, fait sortir 43 feux en « contraires ; ECHEC » (par exemple ANT-LIGHTS-0015 : 633 contraires). Le contrôle des secteurs mord.
- **Vérificateurs voisins**, sans écran, sur ce chantier : tous code 0.

| Vérificateur | Code | Dernière ligne utile |
|---|---|---|
| `verifier_cabines_instructeur` | 0 | (pas de ligne de verdict) |
| `verifier_configurateur_roles` | 0 | 27 contrôles ; conforme |
| `verifier_etoiles` | 0 | 5070 étoiles, 0 fautes ; conforme |
| `verifier_geo` | 0 | conforme |
| `verifier_point_timonerie` | 0 | conforme |
| `verifier_preparation_poste` | 0 | (pas de ligne de verdict) |
| `verifier_prise_navire` | 0 | tous « ok » |
| `verifier_protocole` | 0 | 213 valides, 251 invalides refusées, 0 fautes ; conforme |
| `verifier_reconnexion` | 0 | conforme |
| `verifier_secteur_vue` | 0 | 400 contrôles ; conforme |
| `verifier_trafic_poste` | 0 | tous « ok » |
| `verifier_tuiles_monde` (`manche`) | 0 | 362 tuiles sur 362, 189 placements sur 189 ; conforme |

Seul `verifier_monde_reseau.gd` a changé, et aucun autre script ne l'emploie. Aucun processus de ce chantier ne reste en route : plus aucun godot ; les python encore actifs, vus par leur ligne de commande, sont la suite de `main` et ceux du chantier `cout_pas`.

Ports : le serveur de ce chantier et `verifier_monde_reseau` n'ont employé que 47600 et 47601. Deux voisins n'ont pas eu besoin du port 47300 :
- `verifier_reconnexion` ouvre un port éphémère ;
- `verifier_trafic_poste` ouvre la scène de l'instructeur, qui annonce son adresse par défaut (« serveur 127.0.0.1, port TCP 47300 »), sans « session établie » dans sa sortie. Une tentative de connexion vers la suite de `main` n'est pas exclue.

## Non vérifié, à suivre

- **Portée géographique.** La consigne (§ 11.2) veut un feu vu aussi « dans sa portée géographique (courbure) ». `_animer_feux` ne la joue pas dans `visible`, et le vérificateur ne la contrôle pas. Si c'est un manque de la vue, c'est une tâche pour l'agent `rendu3d`.
- **Feux de jour.** Le vérificateur n'a tourné que de nuit, comme son en-tête le demande. La règle `balisage_allume` y est reprise, mais n'a pas été éprouvée de jour.
- **Ligne de la consigne.** `docs/30_monde.md` § 7.13.2, « À faire », ligne « Ailleurs : Phileas (… le vérificateur ne doit plus attendre allumé un feu…) » : ce point est fait dans ce chantier. La ligne est à mettre à jour par l'orchestrateur ; ce chantier ne touche pas `docs/`.
- **Question ouverte.** `phileas_remarquables_monde.md` signale une question ouverte, avec son défaut : « n'attendre allumé qu'un feu dont le secteur contient l'œil et qui a une portée ». `docs/50_postes.md` n'en porte plus la trace (aucune occurrence trouvée). La correction suit ce défaut, en prenant la portée lumineuse.
- **Zone d'essai.** `verifier_monde_reseau` n'a pas été rejoué sur la zone d'essai du monde (`essai_monde`, absente).
- **Contrôle du fond : remplacé, à décider par l'orchestrateur.** On contrôlait une cote ≥ 9 m au ZH sur la grille d'affichage ; on contrôle maintenant une hauteur sous la quille ≥ 0 m au sondeur, marée comprise. La barre est plus basse et aucune consigne ne fixe un seuil. En rôle `conning`, que l'en-tête admet, l'arrivée des sondes n'est pas vérifiée.
- **Feux jamais vus.** Le rythme des quelque 600 feux jamais vus n'est pas contrôlé : on vérifie seulement qu'ils restent éteints. Il faudrait d'autres positions du navire.
- **Contre-épreuve de la portée.** Seuls les secteurs ont été mis en défaut, pas la portée.
- **Feu vu peu de temps.** Un feu vu brièvement (entrée en portée en fin d'écoute, navire à 4 m/s) peut tenir l'écoute jusqu'au délai et faire échouer sur « écoute inachevée ». Ce n'est pas arrivé en six lancements.

## Références

Documents utilisés :
- `CLAUDE.md` ;
- `docs/00_cadre.md` ;
- `docs/90_organisation.md` ;
- `docs/30_monde.md` § 7.8.4 (remarquables : marque qui nomme un remarquable), § 7.12.1, § 7.13.2 (« À faire ») ;
- `docs/50_postes.md` § 11.2 (balisage et feux : secteur, portée lumineuse, portée géographique) ;
- Phileas : `outils/verifier_monde_reseau.gd`, `poste/vue3d/decor_balisage.gd`, `poste/passerelle_3d.gd` (`_animer_feux`), `socle/feux.gd`, `reseau/protocole.gd` (zone, sondes) ;
- Pytheas : `pytheas/commun/zone.py` (`_pas_message`, `_bathymetrie_pyramide`), `pytheas/serveur/publication.py` (« sondes ») ;
- `monde_production/outils/monde_3d/donnees_moteur.py` ;
- monde `manche` : `balisage.json`, `banque/catalogue.json`, `tuiles/index.json` ;
- journaux `retrait_decoupage.md`, `monde_le_havre_feux_hors_patch_3d.md`, `phileas_remarquables_monde.md`.

Documents utiles :
- AISM E-200-2 (portée lumineuse, loi d'Allard) ;
- OHI S-57 éd. 3.1, catalogue des objets (BCNSPP, TOPMAR, LITFLT ; attributs TOPSHP, EXCLIT).
