<!-- ETDEL © 2026 — journal de la tâche depot_unique_monde (agent monde_socle), 07/12/2026 -->
# depot_unique_monde : rapport

Rien n'est commité ; aucune commande git qui écrit. Tout est dans `Pytheas\monde_production` et le `LISEZMOI.md`
du dossier de sauvegarde.

## Fichiers changés

- `outils/chemins.py` : `SOURCES` = `SIMU_SOURCES` si donnée, sinon `<parent de _SIMU>\_SAUVEGARDE_SOURCES_SIMU\sources_monde` ;
  message sur la sortie d'erreur si le dossier manque (pas d'arrêt à l'import : les essais sans sources tournent).
  Nouveaux : `PYTHEAS` (`RACINE.parent`), `SIMU` (`RACINE.parents[1]`), `CAPTURES` (`SIMU\captures`).
- `config/zones/havre_bassins.toml` : `[fonds.carte]` `source` et `secours` → `reprises/rastermarine_havre_bassins`,
  `reprises/rastermarine_9_havre_bassins` ; commentaire voisin.
- `config/zones/seine_estuaire.toml` : `neufs` → `reprises/banque_neufs_seine` ; `[fonds.carte].source` →
  `reprises/carte_shom_seine_estuaire` ; commentaires voisins. Le nom du dossier `banque_neufs_seine` est gardé :
  `terre.py` le met dans la citation SORIND (`d.name`), qui ne change donc pas.
- Ancrages « premier parent qui a … », qui meurent à l'import sur un clone neuf (`captures` et `outils` ne sont pas
  versionnés), remplacés par des chemins fixes depuis la racine : `monde_3d/generer.py` et `banque_balisage.py`
  (Blender : `SIMU\outils\blender`), `banque_remarquables_neufs.py`, `bati_enrichi.py`, `monde_socle/maree_angleterre_controle.py`,
  `maree_cours_eau.py` (`CAPTURES`), `monde_3d/donnees_moteur.py`, `monde_s57/paquet.py`, `monde_recette/recette.py`
  (`PYTHEAS`).
- `monde_socle/maree_cours_eau_controle.py` : le moteur était `chantiers\maree_monde` ; c'est `PYTHEAS`. Le monde
  donné au lecteur est `build\moteur_sans_maree` (sans `maree\`, n'a pas à exister) : avec `Pytheas\monde\manche`,
  qui a `maree\VE.json`, `maree_monde.py` (l. 190) aurait lu la marée livrée au lieu de `PYTHEAS_MAREE_ESSAI`.
- `monde_3d/bati_enrichi.py` : `git show HEAD:outils/...` → `HEAD:./outils/...` (le chemin d'un `rev:chemin` part de
  la racine du dépôt, désormais `_SIMU`). Les `git show <repère gel>:maitres/...` de `fonds.py` et `navigation.py`
  sont laissés : les repères (`le_havre-gel-2`…) pointent sur l'ancien historique, à la mise en page de Monde, où ce
  chemin est juste.
- **Contrôle retiré de fait** : `monde_3d/donnees_moteur.py` (`controler_monde`) et `monde_s57/paquet.py`
  (`_controler_racine`) sautent, avec une ligne « non comparé », la comparaison à `Pytheas\monde\le_havre` et
  `port_2000` (ancien découpage) quand le dossier manque. Ces dossiers ne sont pas versionnés : sur un clone, la
  comparaison est donc toujours sautée. Sur ce disque, `git status` les montrait non suivis juste après mon
  `uv pip install`, puis ils avaient disparu (dossier introuvable) ; aucune de mes commandes ne les touche (un autre
  agent, sans doute). Sans ce saut, `donnees_moteur --monde --controle` et `paquet --monde --controle` s'arrêtaient sur
  `FileNotFoundError`. Question 2.
- `monde_s57/terre.py` : commentaire (il contenait un caractère de contrôle 0x03 à la place de `\3`).
- `monde_socle/registre.py` : un motif qui commence par `../` est relatif à `sources\` (reprises) ; le manifeste
  d'un tel jeu nomme ses fichiers depuis `sources\` ; contrôle final : chaque dossier de `reprises\` est inscrit.
- `sources/registre.csv` : quatre lignes `reprise_banque_neufs_seine`, `reprise_carte_shom_seine_estuaire`,
  `reprise_rastermarine_9_havre_bassins`, `reprise_rastermarine_havre_bassins` (licence et attribution reprises des
  lignes `shom_raster_marine_*` et des fiches des modèles) ; fichier réécrit trié par l'outil (d'où un diff de 17/13
  lignes) ; `vnf_mouillages` : empreinte écrite à la main (« carte … ; tableau … ») remplacée par celle de l'outil,
  mêmes fichiers (SHA-256 des deux PDF identiques aux anciennes valeurs).
- `requirements.txt` : en-tête ; le module géo vient de `..` (Pytheas du dépôt), plus de `chantiers\geo_monde`.
- `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md` (créé).

## Environnement

`.venv` remis en marche : `uv pip install --offline --python .venv --no-deps -e ..` (depuis `monde_production`) :
pytheas 0.24.0 de `chantiers\geo_monde` remplacé par 0.29.0 de `_SIMU\Pytheas` ; `import pytheas` →
`D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\__init__.py`. Aucun fichier laissé dans `Pytheas` (pas d'`egg-info`). Le
`.venv` déplacé garde l'ancien chemin dans `Scripts\activate.bat` (`_SIMU\Monde\.venv`) : il marche par
`.venv\Scripts\python.exe -m …` seulement ; `activate` est faux. Pour un `.venv` propre, le refaire. Commande qui le refait de zéro, depuis `_SIMU\Pytheas\monde_production` (non essayée : elle
télécharge les paquets) :

```
uv venv .venv --python 3.15
uv pip install --python .venv -r requirements.txt
uv pip install --python .venv --no-deps -e ..
```

## Vérifications (toutes avec `monde_production\.venv\Scripts\python.exe`, depuis `monde_production`)

- `-m outils.monde_socle.verifier_geo` : « module géo conforme à PROJ dans les deux sens » (direct 3,14e-09 m,
  inverse 2,84e-14°, convergence 2,52e-11°).
- Essais des outils : `essai_bati_eau`, `essai_derives`, `essai_feu_obstacle`, `essai_quai_c`, `essai_chenaux`,
  et les fonctions `test_*` de `test_chenal_sondes` (1), `test_classe_a` (3), `test_octets` (5), `test_plans_eau`
  (au chargement ; passe par `recette.pytheas_distribue` = `_SIMU\Pytheas`), `test_base_fonds` (1),
  `test_base_tuile` (2) : 11 modules, 0 échec, 0 sauté.
- Les 13 modules touchés s'importent ; `generer.BLENDER` existe ; `SIMU_SOURCES` vers un dossier absent → le message.
- Outil qui lit les sources : `-m outils.monde_socle.registre` (91 s, 37,69 Go hachés) : « 103 jeux, 15970 fichiers ;
  lignes changées : vnf_mouillages (modifié), les quatre reprises (nouveau) » — les 98 autres empreintes sont
  inchangées. Il s'arrête ensuite sur son contrôle final : 8 dossiers de `telechargements` ni inscrits ni écartés
  (`aism_r0110`, `caterpillar_mak_vm43c_guide`, `emodnet_bathymetrie_poole`, `ign_lidar_hd_seine_aval_bati`,
  `ign_lidar_hd_seine_aval_maitre`, `ign_lidar_hd_seine_aval_pylone`, `ign_rge_alti_rouen_25m`,
  `shom_raster_marine_seine_aval_5m`) : écart antérieur (le registre de la copie `fusion_seine` ne les avait pas),
  non corrigé, question 1. Le registre est écrit avant ce contrôle.
- Les quatre reprises, lues par les fonctions des outils, sans rien écrire : `releve_carte.lire_carte` de
  `havre_bassins` (source et secours reprises : image 4 × 5000 × 14400, pas 1 m) et de `seine_estuaire` (source
  reprise, secours `telechargements` : 4 × 3400 × 15500) ; `terre.modeles` avec `[sources].neufs` : 2350 modèles,
  dont les 11 de `reprises\banque_neufs_seine` (= les 11 `.glb`), citation inchangée.
- Contrôle du paquet, en lecture seule (la partie de `paquet._controler_racine` qui ne refait rien) : dossiers de
  `telechargements` des 39 maîtres tous expliqués ; `mentions.md` de `build\monde` et de `Pytheas\monde\manche` portent
  attribution et licence des 50 jeux ; manifeste de `build\monde` exact (1606 fichiers, version 0fc43c5735c4).
  `Pytheas\monde\manche` : les 1606 fichiers du manifeste identiques à `build\monde`, plus 462 fichiers `carte\`
  hors manifeste (rendus de carte de Pytheas, attendus).
- `-m outils.monde_socle.maree_cours_eau --controle` (163 s, lit les sources Hub'Eau et OSM) : « Contrôles passés » ;
  « moteur de Pytheas (Pytheas) : fichiers chargés ; aux 62 nœuds, hauteur et courant de l'outil à 5.3e-05 près ».
  `maree\fleuves.json` et `plans_eau.json` réécrits aux mêmes octets (comparés à une copie faite avant). Il a écrit
  ses images dans `_SIMU\captures\maree_seine` (hors périmètre, sortie ordinaire de l'outil). Que le moteur a lu
  `PYTHEAS_MAREE_ESSAI` et non la marée livrée : garanti par l'assert à l'import (`build\moteur_sans_maree\maree\VE.json`
  absent, le dossier n'existe pas), pas par ce passage seul.
- `registre.py`, contrôle des reprises (jamais atteint au passage complet) évalué à part : les 4 dossiers de
  `reprises\` = les 4 inscrits.
- `git show HEAD:./outils/monde_3d/bati.py` depuis `monde_production` : lu.
- `git status` du dépôt entier : mes seuls fichiers sont les 17 de `Pytheas\monde_production` ci-dessus ; les autres
  modifiés (`LISEZMOI.md`, `Pytheas\.gitignore`, `construire.ps1`, `pytheas\commun\zone.py`, tests, `chantier.py`,
  `nouveau_chantier.bat`, `REPRISE.md`…) sont d'autres agents.

## Ce qui n'est pas vérifié

- La chaîne entière (des heures), donc ni `grilles`, `monde`, `donnees_moteur --monde --controle`,
  `paquet --monde --controle`, `recette --monde` à la nouvelle place, ni que le monde refait garde la version
  0fc43c5735c4. Ordre, depuis `Pytheas\monde_production` avec `.venv\Scripts\python.exe -m` (docstring de
  `outils/monde_s57/paquet.py` et § 7.12.1) : étapes des maîtres et dérivés de la base (§ 7.8.1), puis
  `outils.monde_3d.grilles --controle`, `outils.monde_socle.maree_cours_eau --controle`, `outils.monde_3d.monde`,
  `outils.monde_3d.donnees_moteur --monde --controle`, `outils.monde_s57.paquet --monde --controle`,
  `outils.monde_recette.recette --monde` ; distribution : copie de `build\monde\` dans `Pytheas\monde\manche\` par
  l'orchestrateur (§ 7.12.1, aucun outil). Preuve complète : cette chaîne sur un clone neuf avec le seul dossier de
  sauvegarde, puis même version de monde et mêmes octets que `Pytheas\monde\manche`. Un clone n'a ni `build\`, ni
  les MNT de base (`maitres\base*\mnt_maitre.tif`, ignorés, refaits par `base_fonds.py`), ni Blender
  (`_SIMU\outils\blender`, ignoré, absent de la sauvegarde) : à refaire ou installer avant (dit dans le LISEZMOI).
- Les outils Blender (`banque_*`, `bati_enrichi`) : seul le chemin de Blender est vérifié.
- `outils/monde_recette/octets.py` : `git show <rev>:config/monde.toml` et `git diff <rev> HEAD -- maree/plans_eau.json`
  ne marchent qu'avec une révision de l'ancien historique (chemin à la racine) ; avec une révision du dépôt unique il
  faudrait `./`. Laissé.
- La recréation du `.venv` de zéro.

## Hors périmètre, à reprendre par l'agent principal

- `CLAUDE.md` (« Dossiers », « Jalon en cours ») : `Monde` dépôt local, `sources\` non versionné, chantiers
  `geo_monde`, `3D`, `seine`… ;
- `docs/30_monde.md` § 7.11.1 (l. 608, 629) et l. 172 : `D:\CLAUDE_CODE\_SIMU\Monde`, `Monde\sources\…` ;
  `docs/recherches/le_havre_fonds_carte_shom.md` l. 59 : `Monde\sources\telechargements\…`.
- `.claude\agents\monde_socle.md` (et les autres agents Monde) : périmètre `config/region_manche.yaml`, `maree/`,
  `outils/monde_socle/` sans le préfixe `Pytheas\monde_production`.
- `reprises\carte_shom_seine_estuaire\source.toml` : chemins absolus vers `D:/CLAUDE_CODE/_SIMU/Monde/sources/…`
  (lus seulement si l'on réassemble la carte ; `carte.tif` suffit aux outils) ; plusieurs `source.toml` de
  `telechargements` citent `pytheas.outils.telecharger_decor` et `osm_pbf`, retirés de Pytheas.

## Questions ouvertes

1. Les 8 dossiers de `telechargements` hors registre : les inscrire ? Défaut : inscrire les six qui ont leur
   `source.toml` (source, licence, date dedans) ; `emodnet_bathymetrie_poole` et `ign_rge_alti_rouen_25m` n'en ont
   pas : origine à retrouver (fiches des bases Poole et Rouen, journaux) avant inscription.
2. Comparaison à l'ancien découpage (`le_havre`, `port_2000`) dans `donnees_moteur --monde --controle` et
   `paquet --monde --controle` : défaut appliqué, sautée et dite quand le dossier manque ; sinon la retirer.
3. `SIMU_SOURCES` remplace tout le chemin du dossier `sources_monde` (lecture retenue) ; autre lecture possible : le
   dossier de sauvegarde, `sources_monde` ajouté par l'outil.
4. Les jeux sans script ni marche suffisante (liste dans le `LISEZMOI.md`) : leur écrire une marche ou un script ?
   Défaut : rien d'ici une reprise de ces sources.

## Références

Documents utilisés :
- `.claude\taches\depot_unique_monde.md` (la tâche).
- `CLAUDE.md` ; `docs/30_monde.md`, § 7.4.3, § 7.11, § 7.12.1.
- `Pytheas\monde_production\outils\chemins.py`, `outils\monde_socle\registre.py`, `outils\monde_s57\paquet.py`
  (ordre de production), `Pytheas\pytheas\serveur\environnement\maree_monde.py` (l. 188–195).

Documents utiles :
- `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md`.
- `Pytheas\monde_production\requirements.txt`.
