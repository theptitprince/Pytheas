<!-- ETDEL © 2026 — agent monde_s57 : fusion de chantier/seine dans chantier/fusion_seine, compte rendu -->
# Fusion de `chantier/seine` (gel 4 de l'estuaire) dans `chantier/fusion_seine`

**Résultat :** commit de fusion `1dae926`, parents bf59821 (3D) et f10c570 (seine). Seules les cellules de l'estuaire et le catalogue changent ; les 32 autres cellules gardent leurs octets. Deux passes donnent les mêmes octets. Rien n'est poussé, et la chaîne du monde n'est pas lancée.

## Conflits et leur résolution
- **Outils de `monde_s57`.** La seine avait recopié les outils de 3D à 451014c (commit 6f58067). J'ai donc fusionné à trois voies avec 451014c pour base (`git merge-file`). Le résultat est l'outil de 3D, plus le seul apport de la seine :
  - `bati.py` : boîtes `[relief].bati` / `[sources].relief_bati`. Seul vrai conflit, un conflit d'emplacement, réglé en gardant les deux ;
  - `fonds.py` : clés `[fonds].sondes_dans_dragues` et `[fonds].raccord_dragues`, lues seulement si la fiche les porte ;
  - `navigation.py` : option `--repere` ;
  - `terre.py` : tours `BCNSPP`, `attributs`, `[sources].neufs`, `relief` nommé, `[gels].repere_3` ;
  - `releve_carte.py` : un éclat isolé reste moins profond ; `--cellule` accepte une zone sans isobathe 10 m ni fond dragué ;
  - `exporteur.py` : message d'erreur du groupe 1 détaillé, sans effet sur les octets.
- **`derives.py`, `squelette.py`, `paquet.py`, `urbanisme.py` et `config/monde.toml`** : versions de 3D, identiques à bf59821. L'exception de la seine qui envoyait les poches d'eau à l'estran n'est pas reprise (règle 4).
- **`config/zones/seine_estuaire.toml`** :
  - conflit `[relief].bati` : gardé ;
  - `[mentions]` : 3D l'avait écrite le 17/11, avant les gels 3 et 4. Je l'ai complétée d'après les SORIND du maître (choix noté) : `ign_lidar_hd_seine_estuaire_bati`, `ign_lidar_hd_amers`, `shom_balisage`, `shom_epaves`, `msi_nga_pub114` (feux contrôlés sur la Pub 114), et la bibliothèque d'ETDEL en `autres` ;
  - `[gels.admis]` : 41 clés, pour la fermeture des poches (voir plus bas).
- **`mnt_maitre.tif`** : refait par `fonds seine_estuaire`, sans `--ecraser`. Il a les mêmes octets que celui de la seine (`1b167def…`), différents de celui de 3D (`cdc30726…`). Les poches n'avaient aucun centre de maille, donc le MNT ne change pas. Tous les contrôles de `fonds` passent, dont « squelette inchangé depuis seine_estuaire-gel-1, hors les écarts admis ».
- **Essais :**
  - `essai_derives` passe et les dix modules fusionnés s'importent ;
  - aucun autre `*_essai.py` ne touche les outils fusionnés (`maree_plans_eau_essai` relève du socle) ;
  - aucun code de zone n'est en double.

## Cellules : SHA-256 avant (`fusion_seine_avant\cellules.sha`) et après les deux passes

`derives` puis `exporteur` sur les 29 zones qui ont une cellule. Les deux passes donnent les mêmes octets.

| Cellule | Avant | Après | État |
|---|---|---|---|
| XX3BEACH | 7b92088f30d5 | 7b92088f30d5 | inchangée |
| XX3BESIN | 94df50c9f217 | 94df50c9f217 | inchangée |
| XX3BSOMM | 345b52f36bfa | 345b52f36bfa | inchangée |
| XX3DIEPP | 7b013929c36d | 7b013929c36d | inchangée |
| XX3FECAM | d17525bf2a0e | d17525bf2a0e | inchangée |
| XX3FLAND | c5e5b149657d | c5e5b149657d | inchangée |
| XX3HAGUE | 26552f15fe8b | 26552f15fe8b | inchangée |
| XX3LBARF | d8dbe3ccae81 | d8dbe3ccae81 | inchangée |
| XX3LBERK | e8601fd28558 | e8601fd28558 | inchangée |
| XX3LCAUX | 6f77ea6b7031 | 6f77ea6b7031 | inchangée |
| XX3LCOSQ | 30a142def13b | 30a142def13b | inchangée |
| XX3LDIEP | 6c2277683d24 | 6c2277683d24 | inchangée |
| XX3LHAGU | 521c75069ce4 | 521c75069ce4 | inchangée |
| XX3LHAVR | a096ce6c2bdd | a096ce6c2bdd | inchangée |
| XX3LNEVI | 722b6a56aeff | 722b6a56aeff | inchangée |
| XX3LSUSX | 4d91c741ca39 | 4d91c741ca39 | inchangée |
| XX3LWIGH | 4be753f08073 | 4be753f08073 | inchangée |
| XX3MERSB | 7d14aec19fd1 | 7d14aec19fd1 | inchangée |
| XX3OPALE | 356e8a63e6ed | 356e8a63e6ed | inchangée |
| XX3OPSUD | 41aec3aaf674 | 41aec3aaf674 | inchangée |
| XX3PCAEN | c17c5d844fbb | c17c5d844fbb | inchangée |
| XX3SAVAL | f47e32b50083 | f47e32b50083 | inchangée |
| XX3SEINE | 14930f0d73b0 | 14930f0d73b0 | inchangée (le gel 4 ne la touche pas) |
| XX3VSAIR | bb88ea6aa0a1 | bb88ea6aa0a1 | inchangée |
| XX4ANAPP | f01fdd5eebf6 | f01fdd5eebf6 | inchangée |
| XX4HBAPP | b2708249aa08 | b2708249aa08 | inchangée |
| XX4LHAPP | 8a19f47d4c42 | 8a19f47d4c42 | inchangée |
| XX4P2APP | d2a1d95e8bc8 | d2a1d95e8bc8 | inchangée |
| XX4SEAPP | (absente) | f84716c57ba9 | changée, attendue : nouvelle dans ce dépôt |
| XX5ANTIF | 3481dc3aa0bd | 3481dc3aa0bd | inchangée |
| XX5LEHAV | 4da8d7a8e291 | 4da8d7a8e291 | inchangée |
| XX5LHBAF | 0b24812fdd2b | 0b24812fdd2b | inchangée |
| XX5P2000 | d7ccf36451f5 | d7ccf36451f5 | inchangée |
| XX5SESTU | (absente) | b487e34ff82e | changée, attendue : nouvelle dans ce dépôt |
| CATALOG.031 | 5186e5cb4317 | 88edba7240fa | changée, attendue |

- **CATALOG.031** : 34 entrées, les 32 d'avant plus XX5SESTU et XX4SEAPP. Le CRC de chaque entrée est celui de sa cellule.
- **Aucune cellule inattendue ne change.**
- Les hachés de XX5SESTU et XX4SEAPP diffèrent de ceux de f10c570 ; c'est attendu. Causes : `derives.py` de 3D (questions 64 et 66) et la fermeture des poches.

## Tuiles que la seine a en plus
Aucune, à aucun niveau (15, 13, 11, 9) : chaque liste de la seine est incluse dans celle de 3D.

## Sort du défaut de `derives`
L'erreur était « faces étroites sans zone de profondeur voisine », POINT 616 753,8 / 467 206,7. Elle est réglée dans le maître, sans exception codée.

Les poches :
- 29 poches d'eau, 108,1 m² en tout (0,5 à 31 m²), nées de la courbe de la PM95 du LiDAR dans les prés salés ;
- aucune ne contient de centre de maille du MNT ;
- ce sont les 29 du journal `monde_seine_reprise_fonds`, dont la question 5 avait pour défaut « les fermer ».

La correction :
- 27 trous de LNDARE_A, chacun bordé par sa propre COALNE_L fermée : l'anneau est retiré ;
- 2 encoches fermées par la limite du patch (616 310 / 467 230 et 618 125 / 466 842) : le sommet intérieur est retiré, les deux sommets restants étant sur la limite ;
- SES-LNDARE-0002, 0003, 0005 et 0006 sont marquées `ecart`, avec leur motif ;
- 29 COALNE_L sont retirées : 0004, puis 0011 à 0043 sauf 0014, 0018, 0028, 0033 et 0035. Leurs identifiants restent dans `ids` ;
- aucun sommet n'était partagé avec un autre objet, sauf un de SES-COALNE-0010, qui est gardé.

Les écarts au gel 1 sont admis dans `[gels.admis]`. La fermeture est acceptée par l'orchestrateur général comme retouche postérieure à la validation du 25/11/2026, nommée ainsi dans le commit. Le maître d'avant est dans `build\sauvegardes\seine_estuaire_maitre_avant_poches.gpkg`.

`derives` passe sur les deux bandes :
- groupe 1 sans trou ni chevauchement ;
- carte jamais plus profonde que le MNT, en 794 006 centres de mailles ;
- 204 sondes en bande 5, 18 en bande 4.

## Fichiers non versionnés copiés de `chantiers\seine\build`
`derives/seine_estuaire`, `carte_shom/seine_estuaire` (sans les dossiers `essai*`), `releve_seine`, `apercus/seine_estuaire` (par-dessus celui de 3D) et `rapports/seine_estuaire_amers.md`.

## Pas vérifié
- **Recette par zone de seine_estuaire : non concluante.** Elle donne 3 contrôles OK sur 15 : maître, marques à moins de 20 m de leur support, journal des écarts. `recette --zone` lit le monde 3D de l'ancien découpage dans `build/godot/`. Celui de la copie est le monde du Havre, et il n'y a ni `bathy/seine_estuaire.json` ni monde de l'estuaire. Les contrôles cellule, fonds et bouées sont donc interrompus (FileNotFoundError), et les contrôles 3D comparent un autre monde. Il faudrait `generer --zone seine_estuaire` puis `donnees_moteur`, ce qui relève de la chaîne que la tâche interdit. Les contrôles propres à `derives`, `exporteur` et `fonds` passent tous.
- Aucune autre zone n'a de cellule changée : aucune autre recette n'était due.
- `navigation`, `terre` et `bati` fusionnés ne sont pas rejoués sur le maître du gel 4, ni `releve_carte seine_estuaire --cellule`.
- Les repères `seine_estuaire-gel-3` et `-gel-4` ne sont pas posés : la fiche pointe `repere_3 = db27c0c`.
- `[sources].neufs` de la fiche lit `chantiers\3D\build\banque_neufs_seine`, une dépendance à un chantier à régler avant la distribution.

## Références
Documents utilisés : `.claude/taches/monde_fusion_seine.md` ; `docs/30_monde.md` (§ 7.6.4, § 7.8.1, questions 59 à 70) ; journaux `monde_seine_reprise_fonds.md` et `monde_antifer_derives_isobathe.md` ; `fusion_seine_avant/cellules.sha` ; `outils/monde_s57/` (derives, fonds, exporteur, navigation, gabarit) et `outils/monde_recette/recette.py` ; `git log cb47aff..f10c570` et `cb47aff..bf59821`.
Documents utiles : `docs/00_cadre.md`, `docs/90_organisation.md`, journal `monde_seine.md`.
