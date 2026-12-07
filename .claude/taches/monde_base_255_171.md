Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de la côte anglaise est** (tuiles 9/256/171, 9/257/171, 9/255/171 ; rangs 90 à 99). Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris) : elles s'appliquent telles quelles. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est_255`, branche `chantier/manche_angl_est_255`, coupée de la tête de `chantier/manche_angl_est` (commit donné au lancement). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_est\255\` de ton scratchpad.

**Ce travail est une préparation, en parallèle de la chaîne de 9/257/171 qui tourne dans `chantiers\manche_angl_est` : léger, aucune chaîne du monde (`grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve` interdits).** N'arrête que tes propres processus. Si l'orchestrateur annonce une plage de calme, suspends tes calculs.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_base_256_171.md`, `monde_base_257_171.md` et leurs journaux `journal\monde_base_256_171.md`, `journal\monde_raccord_256_171.md`, `journal\monde_newhaven_chenal.md`, `journal\monde_base_257_171.md` (ton modèle direct : mêmes clés de fiche, `[[fonds.chenaux]]`, couture et marge). Le journal de la voie ouest pour 9/254/172 (`base_wight`), s'il existe. Puis `docs/30_monde.md` § 7.3.4, 7.4, 7.5.2, 7.6.4, 7.10.5, 7.12, et les questions 45, 56, 59, 60 et 62.

## 0. Point de départ
Recopie dans ta copie `build\` et les `maitres\base*\mnt_maitre.tif` de `chantiers\manche_angl_est` (lecture seule là-bas), comme le disent les règles des voies ; vérifie l'arbre propre et l'empreinte de chaque MNT face à sa fiche. Pas de recette ni de preuve (pas de chaîne ici).

## Règles et décisions d'ETDEL
- 21/11/2026 : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 24/11/2026 : règles et décisions à la lettre, sans cas particulier ; un écart à la réalité se note, il ne se corrige pas par une exception.
- Terre anglaise (question 45) : OS Terrain 50 ; attribution « Contains OS data © Crown copyright and database right 2026 » ; donnée jamais versionnée.
- 25/11/2026 : téléchargements autorisés sans compte, rangés (`Monde\sources\telechargements\<jeu>\`, `source.toml`, ligne en fin de `TABLE` de `telecharger.py`, ligne en fin de `sources/registre.csv`, mention au `[mentions]`). Vérifie d'abord le disque ; `osm_geofabrik_west_sussex` et `emodnet_bathymetrie_angleterre_est` y sont déjà.
- 26/11/2026, § 7.10.5 : un port ou chenal classé simulé que le fond mesuré ferme à la BM reçoit la profondeur publiée le long du chenal balisé par `[[fonds.chenaux]]` (source citée, tracé et largeur `# ESTIME` sauf valeur publiée, jamais plus profond que le publié, ni quai ni ouvrage) ; une base plus profonde que la carte est admise (classe G), listée.
- 26/11/2026 : la marge d'un MNT de base est lue par les dérivés, l'exporteur et la bathy du moteur ; elle se fait avec les sources de la voisine. Une couture se juge par le contrôle `base_couture` tel qu'il est.
- Balisage : si `python -m outils.monde_s57.base_balisage --zone base_brighton --compter` trouve des objets, ajoute "shom_balisage" et "osm_overpass_manche" à `[mentions].registre`.

## Tuile 9/255/171, en base seule
La tuile va de 0,703125° O à 0° et de 50,7364551° à 51,1793430° N ; son bord Nord est le bord du monde. Elle porte la côte de Bognor Regis (selon le méridien) à Seaford : Littlehampton et l'Arun, Worthing, Shoreham et l'Adur, Brighton, Newhaven côté Ouest de 0° s'il y déborde.
- **Fenêtre** `base_brighton`, code **BBRI**, cellule **XX3BRIGH**, **rang 92**, bornée sur toute la tuile :
  - côté Est (0°) : les sommets Ouest de `base_hastings`, repris tels quels ([593247.92 ; 659821.59] et [594123.10 ; 610554.42]) ; même liste `nm_odn` que `base_hastings` au bord ;
  - côté Sud : les sommets Nord de `base_large_sussex` (XX3LSUSX, 9/255/172), repris tels quels ;
  - côté Ouest (0,703125° O) : le coin Sud-Ouest est le coin Nord-Est de `base_wight`, **[544489.69 ; 609905.24]** (sommet 85 de son contour), repris tel quel ; au Nord de ce coin, tu fixes les sommets du méridien (deux sommets selon la règle des méridiens, bord Nord à 51,1793430° N), que la voie ouest reprendra pour 9/254/171 : dis-les au compte rendu, au centimètre ;
  - bord Nord au bord de la tuile, arrondi comme `base_hastings` ;
  - mer égale au bit, côte et isobathes jointives à 0,00 m avec chaque voisine ; marges faites avec les sources des voisines ;
  - mêmes clés de fiche que `base_hastings`, transformateur exact, `[mentions]` complètes, cellule en édition 1.
- **Terre** : OS Terrain 50 ; ODN vers NM par la méthode de `base_hastings` (Brighton Marina et marégraphes voisins, `# ESTIME`) ; trait de côte Overpass (`solent_sussex`, `sussex_kent`) à la PM95 du lieu.
- **Mer** : MNT de façade HOMONIM NM ; EMODnet où il manque ; la carte du SHOM si la collection d'ETDEL la couvre au niveau 14 au moins (sinon dis-le). Aucune maille sans source.
- **Cours d'eau et ports** (§ 7.5.2, lu sur la Pub 191 (`Monde\sources\telechargements\msi_nga\Pub191bk.pdf`), la carte ou le site du port, jamais demandé à ETDEL) : classe Shoreham (Adur, bassin à écluse de Southwick), Littlehampton (Arun), Brighton Marina, Newhaven si dans la tuile, et tout autre plan d'eau. Simulée : la partie naviguée en commerce par des navires de 50 m ; le reste en décor derrière une barrière invisible. Bassin à écluse simulé : `[[plans_eau]]`, PM − 0,50 m ; en décor : noté. Port simulé fermé à la BM : `[[fonds.chenaux]]` aux profondeurs publiées. Écris le classement dans `[eau.classement]`, une ligne par plan d'eau avec sa source.
- **Question 59** : chiffre ce que donne `monde.py` tel qu'il est dans ta copie ; écart restant noté, sans retouche.
- **Tuiles de 11** : celles qui portent la côte ou un estran au-dessus du ZH du lieu ; dis lesquelles et pourquoi.
- Prépare les lignes de `config/monde.toml` (rang 92, fenêtre en fin de `base`, tuiles de 9 et de 11) **sans les écrire** : donne-les au compte rendu ; l'orchestrateur les écrit avant la chaîne.
- **Outils communs** : aucun changement ; si l'un est nécessaire, arrête-toi et dis-le.
- **Couture** avec XX3HASTI et les fenêtres de 9/255/172 par `base_couture` ; vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_255_171\`, trois au plus : la tuile vue de haut, Shoreham (eau, classement, fonds), une jointure.

N'écris que dans ta copie, ton scratchpad, les sous-dossiers de tes téléchargements et le dossier des vues. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`, ni à `chantiers\manche_angl_est`.

**Commit** sur `chantier/manche_angl_est_255` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — tuile 9/255/171 (préparation, avant la chaîne) : … » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; ni MNT ni donnée tierce.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_171.md`, 20 lignes au plus : point de départ ; téléchargements ; fenêtre, sommets, cellule ; terre ; mer et sources ; cours d'eau et ports, classement ; question 59 ; tuiles de 11 et lignes de `monde.toml` ; couture ; commit ; ce qui n'a pas été fait ou vérifié. Termine par les références. Réponse finale : cinq lignes.
