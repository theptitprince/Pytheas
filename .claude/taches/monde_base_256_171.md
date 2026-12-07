Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de la côte anglaise est** (tuiles 9/256/171, 9/257/171, 9/255/171 ; rangs 90 à 99). Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris) : elles s'appliquent telles quelles. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_est\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_base_256_172.md` et les journaux `journal\monde_base_256_172.md` et `journal\monde_raccord_256_172.md` (Beachy Head, ton modèle : terre anglaise, ODN, EMODnet) ; `journal\monde_raccord_ext_nord.md` ; `journal\monde_cours_eau_classement.md` ; `journal\monde_base_257_173.md` (ports simulés en base : Dieppe, Le Tréport). Puis `docs/30_monde.md` § 7.3.4, 7.4.1, 7.4.2, 7.5.2, 7.6.4, 7.12, et les questions 45, 56, 59, 60 et 62.

## Règles d'ETDEL
- 21/11/2026 : la côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- 24/11/2026 : règles et décisions à la lettre, sans cas particulier ; un écart à la réalité se note, il ne se corrige pas par une exception.
- Terre anglaise (question 45) : OS Terrain 50 accordé pour le relief à terre ; attribution « Contains OS data © Crown copyright and database right 2026 » dans `[mentions]` ; donnée jamais versionnée.

## Téléchargements accordés
Accord de l'orchestrateur général du 25/11/2026, par délégation d'ETDEL du 22/11/2026 (question 45), pour les trois jeux d'un coup. Chacun par une ligne en fin de `TABLE` de `outils/monde_socle/telecharger.py` (comme `emodnet_bathymetrie_beachy` et `osm_geofabrik`), dans son sous-dossier propre de `Monde\sources\telechargements\`, une ligne en fin de `sources/registre.csv` (licence, date, empreinte), mention au `[mentions]` de la fiche. Vérifie d'abord qu'il n'est pas déjà sur le disque. Si un service demande un compte, ou si la taille dépasse nettement l'annonce, arrête-toi et dis-le. **Rien d'autre à télécharger** : un autre manque se liste (source, URL, licence, taille, usage) et t'arrête.
1. `osm_geofabrik_east_sussex` : `https://download.geofabrik.de/europe/united-kingdom/england/east-sussex-latest.osm.pbf`, ODbL 1.0, 22,4 Mo (données du 25/11/2026). Usage : surfaces d'eau et rivières (Ouse à Newhaven, Cuckmere, Pevensey Haven) ; le trait de côte reste celui de l'extrait Overpass `sussex_kent`, comme `base_beachy_head`, pour l'égalité au bord Sud.
2. `emodnet_bathymetrie_angleterre_est` : EMODnet Digital Bathymetry, `emodnet__mean`, extrait WCS `https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.73,51.18)&subset=Long(-0.71,1.41)&format=image/tiff`, CC-BY 4.0, environ 4 à 8 Mo ; il sert aux trois tuiles de la voie. Usage : `[sources].large_secours`, frange côtière sans MNT de façade, LAT ramené au NM par `maree/ZH.f32`, pixels plus hauts que la PM95 non lus (règle de a7a68d1).
3. `osm_geofabrik_west_sussex` : `https://download.geofabrik.de/europe/united-kingdom/england/west-sussex-latest.osm.pbf`, ODbL 1.0, 50,2 Mo. Usage : la tuile 9/255/171 (Adur, Arun), plus tard ; télécharge-le avec les deux autres et inscris-le au registre, sans l'employer ici.

Liste au compte rendu les mentions de ces jeux pour l'écran « À propos ».

## 0. Point de départ
Copie coupée de `chantier/3D` à bf59821 ; `build\` et les 28 `maitres\base*\mnt_maitre.tif` y sont recopiés de `chantiers\3D` ; `build/monde` à la version **2f19920e740e**. Vérifie l'arbre propre, l'empreinte de chaque MNT recopié face à sa fiche et la version du monde, puis rejoue `recette --monde` et `preuve --monde`. Ne lis plus rien dans `chantiers\3D\build`.

## 1. Tuile 9/256/171, en base seule
La tuile va de 0° à 0,703125° E et de 50,7364551° à 51,1793430° N ; son bord Nord est le bord du monde (rien au-delà). Elle porte la côte de Seaford à Hastings : Newhaven, Cuckmere, Eastbourne, Pevensey, Bexhill, Hastings ; au Nord, la terre du Sussex.
- **Fenêtre** `base_hastings`, code **BHAS**, cellule **XX3HASTI** (réservés avec la voie ouest ; ne les change pas), **rang 90**, bornée sur toute la tuile :
  - côté Sud : les sommets Nord de `base_beachy_head`, repris tels quels ; mer égale au bit, côte et isobathes jointives à 0,00 m avec XX3BEACH ;
  - côté Ouest (0°) et côté Est (0,703125° E) : tu les fixes, les tuiles voisines de la voie (255/171, 257/171) les reprendront : dis-les au compte rendu, sommet par sommet ;
  - bord Nord au bord de la tuile, arrondi comme `base_large_sussex` le fait au Sud ;
  - mêmes clés de fiche que `base_beachy_head` (`[sources].osm` en `.json` Overpass, `relief_odn`, `large`, `large_secours`), plus l'extrait Geofabrik pour l'eau intérieure ;
  - transformateur exact, `[mentions]` complètes, cellule en édition 1.
- **Terre** : relief OS Terrain 50 (dalles TQ et TV du paquet GB déjà sur le disque ; une extraction du zip local n'est pas un téléchargement), ODN ramené au NM par la méthode de `base_beachy_head` (marégraphes à niveau moyen publié en ODN, interpolés, source citée, `# ESTIME`) ; trait de côte à la PM95 du lieu (`maree/PM95.f32`). Dis le relief de la falaise des Seven Sisters et de Fairlight face à une source ouverte.
- **Mer** : MNT de façade HOMONIM NM ; EMODnet là où il manque ; la carte du SHOM si la collection d'ETDEL la couvre au niveau 14 au moins (sinon dis-le, comme pour Beachy Head). Aucune maille sans source.
- **Cours d'eau et ports** (§ 7.5.2, lu sur la carte, la Pub 191 ou le site du port, jamais demandé à ETDEL) : classe Newhaven (Ouse), la Cuckmere, Sovereign Harbour à Eastbourne, Pevensey Haven, et tout autre plan d'eau que tu trouves. Simulée : la partie naviguée en commerce par des navires de 50 m (en eau, fonds, marée) ; le reste en décor derrière une barrière invisible au maître. Un bassin tenu par une écluse : `[[plans_eau]]`, chaîne de la marée, PM − 0,50 m, s'il est simulé ; noté seulement s'il est en décor. La base ignore les ports (ni quai, ni digue : question 60). Écris le classement dans `[eau.classement]`, une ligne par plan d'eau avec sa source.
- **ZH et PM95 du lieu** (question 59 ; ne touche pas à `monde.py`) : chiffre sur ta tuile les nœuds d'eau au-dessus du ZH du monde (−4,79 m), et les terres basses (Pevensey Levels) sous la PM95 du lieu relevées puis peintes en estran au seuil fixe de 3,15 m : surfaces, tuiles touchées. Une tâche à part le corrigera.
- **Tuiles de 11** : celles qui portent la côte ou un estran au-dessus du ZH, mêmes critères que les voies précédentes ; dis lesquelles et pourquoi, avec la distance à la côte des autres.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (`[maitres]` en ordre croissant des rangs : 90 après les rangs déjà là, fenêtre en fin de la liste `base`, tuiles de 11 et de 9, commentaires datés). Puis :
  1. `grilles --controle`, deux fois si la première s'arrête sur « fonds_25 change » ;
  2. `monde --tuile 9/256/171 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle` ;
  4. `paquet --monde --controle` ;
  5. `recette --monde` ;
  6. `preuve --monde` ;
  7. `monde --controle` ;
  8. `paquet --monde --controle`, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée, disque = manifeste.
- **Outils communs** : seulement si nécessaire ; toutes les autres fenêtres aux mêmes octets, prouvé sur trois au moins (dont `base_beachy_head`), sinon arrête-toi et dis-le. Chaque changement se dit, fichier par fichier. Jamais `outils/monde_socle/maree_*.py`.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_256_171\`, trois au plus : la tuile vue de haut, Newhaven (eau, classement, barrière), la jointure avec XX3BEACH.

N'écris que dans ta copie, ton scratchpad, les sous-dossiers des deux téléchargements et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde sur la machine. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_angl_est`, contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/256/171 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; ni MNT, ni donnée OS, OSM ou EMODnet dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_256_171.md`, 20 lignes au plus, dans cet ordre : point de départ ; téléchargements ; fenêtre, sommets des bords Ouest et Est, cellule ; terre (relief, ODN vers NM, côte) ; mer et sources ; cours d'eau et ports, classement ; ZH et PM95 du lieu, chiffrés ; tuiles de 11 ; mailles sans source ; outils communs ; monde, recette, preuve ; ce que le raccord devra regarder ; le commit ; ce qui n'a pas été fait ou vérifié. Termine par les références (documents utilisés, puis utiles). Réponse finale : cinq lignes.
