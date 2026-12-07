<!-- ETDEL © 2026 — compte rendu de la tâche monde_plans_eau_havre (agent monde_s57) -->
# Plans d'eau du Havre : canal et porte de Tancarville, scission de PDM-PLANS-0001 (24/11/2026)

**À savoir d'abord : le canal de Tancarville est un plan d'eau posé sur de la terre.** La consigne demandait le contour d'eau du canal au niveau 13 ; ce niveau n'a pas d'eau au canal. Sur les tuiles 13/4100 à 4106, le canal est à 3,16–3,18 m NM : c'est la PM95 de la base, qui écarte la relation OSM 1742700 (`region_manche.toml`). Le prolongement a donc été tracé d'après OSM. Ses 219 ha sont à terre dans la 3D et dans la grille physique. C'est la question 69 de `docs/30_monde.md`, avec son défaut : laissé tel quel jusqu'à un maître du canal ou un canal en eau dans la base, hors du périmètre de monde_s57.

## Ce qui est fait
- **Canal de Tancarville.** `prolongement` de HBF-PLANS-0001 est maintenant un polygone en Lambert, de la forme de `zone` (219,28 ha, 634 sommets, un anneau), tracé ainsi :
  - le polygone OSM du canal (relation 1742700), avec son île de 0,69 ha comblée, car un anneau seul est permis ;
  - plus l'écluse Nord de Tancarville : la porte amont (relation 13547876), la chambre (relation 13547875) et la moitié Ouest de la porte aval (relation 13547874), jusqu'au segment de la porte ;
  - moins la zone de HBF-PLANS-0001. La frontière commune est la jonction de 117 m, aux sommets du contour du maître.

  Le commentaire de la fiche cite la source et la méthode.
- **Porte HBF-PORTE-0005**, `entre = ["HBF-PLANS-0001", "mer"]`.
  - Segment : l'axe de la porte aval de l'écluse Nord (relation 13547874), des milieux de ses petits côtés (17,41 m), sur le bord du prolongement.
  - Milieu (629 999,38 / 470 930,20) : dans le couloir de la Seine de `maree/fleuves.json`, lu par le lecteur du moteur (`Fleuve.reperer` de Pytheas). Il est sur le segment 31, à 353 m de l'axe pour une demi-largeur de 489 m, et à 2,5 m de l'eau OSM de la Seine.
  - Choix de l'écluse : OSM en a deux, la Nord (6 504 m²) et la Sud, « Nouvelle Écluse », way/82884771 (4 917 m²). J'ai pris la plus grande chambre.
  - Limite connue : l'écluse Sud et le bras du canal qui y mène restent hors de tout plan. Le bras jusqu'à x ≈ 629 389 est dans le prolongement ; la chambre Sud n'y est pas. Pas de mâts relevés.
- **Scission de PDM-PLANS-0001.** La fiche l'avait déjà ; il restait la couche `plans_eau` du maître, qui ne portait qu'un objet.
  - La couche est refaite comme squelette.py, sans refaire le squelette gelé : l'eau de la couche coupée par les trois zones de la fiche. Résultat : PDM-PLANS-0001 667 593,77 m², PDM-PLANS-0002 (sas Quinette) 7 838,91 m², PDM-PLANS-0003 (sas de la Citadelle) 4 591,16 m². Les 0,56 m² hors des trois zones sont les arrondis déjà notés.
  - FIDN 16906 et 16907 pour les deux plans neufs ; PDM-PLANS-0001 garde son FIDN et sa SORDAT.
  - Journal des écarts : `ecart` et `ecart_motif` sont posés sur les trois objets, avec la correspondance 0001 → 0001, 0002 et 0003. La SORIND de 0001 suit la fiche (porte Est du sas Quinette).
  - `[gels.admis]` de port_2000 : `PDM-PLANS-0002` et `PDM-PLANS-0003` sont ajoutés, et le motif des clés de PDM-PLANS-0001 cite la question 65. `ecarts_au_gel` ne rend aucun écart non admis face aux gels 1, 2, 3 et 4.
  - Le commentaire « couche non refaite » de la fiche est remplacé.
- **Cellule de port_2000 : elle ne change pas, et l'édition 5 reste.** `plans_eau` n'est pas dans `gabarit.COUCHES`, et l'exporteur ne lit que ces couches.

## Contrôles
- Tout id cité dans `entre` existe, et chaque plan « ecluse » (6) atteint une porte « mer ». Les id sont les mêmes dans les fiches et dans les couches.
- Aucune surface d'eau n'est dans deux plans : 0 m² entre les couches, 0 m² entre les zones, et le prolongement ne recouvre aucune autre zone ni couche.
- Les milieux des portes « mer » sont tous dans la grille de 1 500 m ; HBF-PORTE-0005 est aussi dans le couloir de la Seine.
- `recette --zone port_2000` donne le même résultat avant et après (maître d'origine rejoué) : 4 échecs sur 15, 115 écarts, tous venus de l'ancien découpage `build/godot` du 15/11, périmé. Le contrôle maître ↔ XX5P2000 passe.
- `recette --zone havre_bassins` : seul le contrôle du maître passe. Les autres n'ont pas leurs entrées dans cette copie : ni ancien découpage de la zone, ni cellules dans `ENC_ROOT`. Le maître de havre_bassins n'est pas touché ; seule sa fiche l'est, sur des clés qu'aucun outil de la chaîne ne lit.
- Deux passes sur le maître port_2000, chacune depuis le maître du dépôt : le contenu des tables est identique. Ce ne sont pas les octets : le gpkg porte les dates d'écriture de GDAL.
- Je n'ai pas relancé l'exporteur. L'orchestrateur écrit dans le même `ENC_ROOT`, et `CATALOG.031` est partagé. La cellule est inchangée par construction (voir plus haut) ; elle n'est pas prouvée aux octets.

## Pas fait
- La chaîne du monde n'est pas lancée, comme demandé.
- `maree_cours_eau.py` ne lit pas encore `prolongement` ni `[[portes]]` dans cette copie ; c'est à l'orchestrateur de la marée.
- Scripts de la tâche, dans le scratchpad : `canal.py`, `ecrire_fiche.py`, `scission.py`, `controle.py`.
- Commit fa36d9d sur `chantier/3D`, non poussé. `docs/30_monde.md` (question 69) est hors du dépôt Monde, donc non commité.

## Références
Documents utilisés :
- tâche `.claude/taches/monde_plans_eau_havre.md` ; journal `monde_havre_bassins.md` ;
- `docs/30_monde.md` : § 7.6.6, § 7.11.4, questions 65 et 68 ;
- fiches `havre_bassins.toml`, `port_2000.toml`, `base.toml` et `region_manche.toml`, `config/monde.toml` ;
- OSM, extrait Geofabrik de Haute-Normandie du 02/11/2026 : relations 1742700, 13547874 à 13547876 et 4107891, way 82884771 ;
- `maree/fleuves.json`, `maree/PM95.json` ; Pytheas `pytheas/commun/maree.py` (`Fleuve`).

Documents utiles :
- cotes et dimensions publiées des écluses de Tancarville (HAROPA, VNF), pour départager les deux écluses et poser les mâts.
